package top.fifthlight.armorstand.client.renderer

import com.mojang.blaze3d.systems.RenderSystem
import com.mojang.blaze3d.vertex.PoseStack
import net.minecraft.client.Minecraft
import net.minecraft.client.renderer.MultiBufferSource
import net.minecraft.client.renderer.entity.EntityRenderer
import net.minecraft.client.renderer.entity.EntityRendererProvider
import net.minecraft.client.renderer.entity.state.EntityRenderState
import net.minecraft.resources.ResourceLocation
import top.fifthlight.armorstand.entity.UltramanEntity
import top.fifthlight.armorstand.util.RendererManager
import top.fifthlight.blazerod.api.loader.ModelLoaderFactory
import top.fifthlight.blazerod.api.resource.ModelInstance
import top.fifthlight.blazerod.api.resource.ModelInstanceFactory
import top.fifthlight.blazerod.api.resource.RenderScene
import top.fifthlight.blazerod.model.formats.ModelFileLoaders
import java.nio.file.Path
import java.util.WeakHashMap

class UltramanRenderState : EntityRenderState() {
    var modelInstance: ModelInstance? = null
}

class UltramanEntityRenderer(context: EntityRendererProvider.Context) : EntityRenderer<UltramanEntity, UltramanRenderState>(context) {

    companion object {
        var scene: RenderScene? = null
        var loading = false

        fun ensureLoaded() {
            if (scene != null || loading) return
            loading = true

            try {
                val resource = UltramanEntityRenderer::class.java.classLoader.getResource("assets/armorstand/models/ultraman/Taiga.pmx")
                if (resource == null) {
                    println("Ultraman model not found!")
                    return
                }
                val uri = resource.toURI()

                if (uri.scheme == "jar") {
                     try {
                        java.nio.file.FileSystems.newFileSystem(uri, emptyMap<String, Any>())
                    } catch (e: Exception) {
                        // Ignore if already exists
                    }
                }

                val path = Path.of(uri)
                val result = ModelFileLoaders.probeAndLoad(path)
                if (result != null) {
                    ModelLoaderFactory.create().loadModelAsFuture(result.model!!).thenAccept { s ->
                        scene = s
                        scene?.increaseReferenceCount()
                    }.exceptionally { e ->
                        e.printStackTrace()
                        loading = false
                        null
                    }
                }
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    private val instances = WeakHashMap<UltramanEntity, ModelInstance>()

    override fun createRenderState(): UltramanRenderState {
        return UltramanRenderState()
    }

    override fun extractRenderState(entity: UltramanEntity, state: UltramanRenderState, partialTick: Float) {
        super.extractRenderState(entity, state, partialTick)
        ensureLoaded()
        val currentScene = scene ?: return

        val instance = instances.computeIfAbsent(entity) {
             val inst = ModelInstanceFactory.of(currentScene)
             inst.increaseReferenceCount()
             inst
        }
        instance.updateRenderData()
        state.modelInstance = instance
    }

    // In 1.21.2+ / 1.21.8, getTextureLocation is often part of state or EntityRenderer
    // But based on previous logs, I need to check if I am implementing the right method.
    // EntityRenderer<T, S> usually requires getTextureLocation(S state).
    // Let's implement it correctly.
    fun getTextureLocation(state: UltramanRenderState): ResourceLocation {
        return ResourceLocation.fromNamespaceAndPath("armorstand", "ultraman")
    }

    override fun render(
        state: UltramanRenderState,
        poseStack: PoseStack,
        buffer: MultiBufferSource,
        packedLight: Int
    ) {
        super.render(state, poseStack, buffer, packedLight)
        val instance = state.modelInstance ?: return
        val currentScene = scene ?: return

        val renderer = RendererManager.currentRenderer ?: return

        poseStack.pushPose()
        poseStack.scale(0.1f, 0.1f, 0.1f) // Guessing scale.

        val matrix = poseStack.last().pose()

        val mainTarget = Minecraft.getInstance().mainRenderTarget
        val colorFrameBuffer = RenderSystem.outputColorTextureOverride ?: mainTarget.colorTextureView!!
        val depthFrameBuffer = RenderSystem.outputDepthTextureOverride ?: mainTarget.depthTextureView

        val task = instance.createRenderTask(matrix, packedLight, 0)
        renderer.render(colorFrameBuffer, depthFrameBuffer, task, currentScene)
        task.release()

        poseStack.popPose()
    }
}
