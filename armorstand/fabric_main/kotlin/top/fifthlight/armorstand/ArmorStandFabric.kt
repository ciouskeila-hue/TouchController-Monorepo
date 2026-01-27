package top.fifthlight.armorstand

import net.fabricmc.api.ModInitializer
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry
import net.fabricmc.fabric.api.networking.v1.PlayerLookup
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking
import net.fabricmc.fabric.api.`object`.builder.v1.entity.FabricDefaultAttributeRegistry
import net.minecraft.core.Registry
import net.minecraft.core.registries.BuiltInRegistries
import net.minecraft.resources.ResourceLocation
import net.minecraft.resources.ResourceKey
import net.minecraft.server.MinecraftServer
import net.minecraft.world.entity.EntityType
import net.minecraft.world.entity.MobCategory
import net.minecraft.world.item.Item
import net.minecraft.world.item.SpawnEggItem
import top.fifthlight.armorstand.entity.UltramanEntity
import top.fifthlight.armorstand.network.ModelUpdateC2SPayload
import top.fifthlight.armorstand.network.PlayerModelUpdateS2CPayload
import top.fifthlight.armorstand.server.ServerModelPathManager

abstract class ArmorStandFabric : ArmorStand, ModInitializer {
    private var server: MinecraftServer? = null

    companion object {
        val ULTRAMAN_KEY: ResourceKey<EntityType<*>> = ResourceKey.create(
            BuiltInRegistries.ENTITY_TYPE.key(),
            ResourceLocation.fromNamespaceAndPath("armorstand", "ultraman")
        )

        val ULTRAMAN_ENTITY: EntityType<UltramanEntity> = Registry.register(
            BuiltInRegistries.ENTITY_TYPE,
            ULTRAMAN_KEY,
            EntityType.Builder.of(::UltramanEntity, MobCategory.CREATURE)
                .sized(0.6f, 1.8f)
                .build(ULTRAMAN_KEY)
        )

        val ULTRAMAN_SPAWN_EGG_KEY = ResourceKey.create(
            BuiltInRegistries.ITEM.key(),
            ResourceLocation.fromNamespaceAndPath("armorstand", "ultraman_spawn_egg")
        )

        val ULTRAMAN_SPAWN_EGG = Registry.register(
            BuiltInRegistries.ITEM,
            ULTRAMAN_SPAWN_EGG_KEY,
            SpawnEggItem(ULTRAMAN_ENTITY, Item.Properties().setId(ULTRAMAN_SPAWN_EGG_KEY))
        )
    }

    override fun onInitialize() {
        FabricDefaultAttributeRegistry.register(ULTRAMAN_ENTITY, UltramanEntity.createAttributes())
        ArmorStand.instance = this
        PayloadTypeRegistry.playS2C().register(PlayerModelUpdateS2CPayload.ID, PlayerModelUpdateS2CPayload.STREAM_CODEC)
        PayloadTypeRegistry.playC2S().register(ModelUpdateC2SPayload.ID, ModelUpdateC2SPayload.STREAM_CODEC)

        ServerModelPathManager.onUpdateListener = { uuid, hash ->
            server?.let { server ->
                val payload = PlayerModelUpdateS2CPayload(uuid, hash)
                for (player in PlayerLookup.all(server)) {
                    if (player.uuid == uuid) {
                        continue
                    }
                    ServerPlayNetworking.send(player, payload)
                }
            }
        }
        ServerPlayConnectionEvents.JOIN.register { handler, sender, server ->
            for ((uuid, hash) in ServerModelPathManager.getModels()) {
                if (handler.player.uuid == uuid) {
                    continue
                }
                sender.sendPacket(PlayerModelUpdateS2CPayload(uuid, hash))
            }
        }
        ServerPlayConnectionEvents.DISCONNECT.register { handler, server ->
            ServerModelPathManager.update(handler.player.uuid, null)
        }
        ServerPlayNetworking.registerGlobalReceiver(ModelUpdateC2SPayload.ID) { payload, context ->
            ServerModelPathManager.update(context.player().uuid, payload.modelHash)
        }
        ServerLifecycleEvents.SERVER_STARTING.register { server ->
            this.server = server
        }
        ServerLifecycleEvents.SERVER_STOPPED.register {
            ServerModelPathManager.clear()
        }
    }
}
