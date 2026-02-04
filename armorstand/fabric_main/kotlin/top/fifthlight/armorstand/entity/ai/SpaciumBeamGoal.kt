package top.fifthlight.armorstand.entity.ai

import net.minecraft.core.particles.ParticleTypes
import net.minecraft.server.level.ServerLevel
import net.minecraft.world.entity.LivingEntity
import net.minecraft.world.entity.PathfinderMob
import net.minecraft.world.entity.ai.goal.Goal
import java.util.EnumSet

class SpaciumBeamGoal(private val mob: PathfinderMob) : Goal() {
    private var attackTime = 0

    init {
        this.flags = EnumSet.of(Flag.MOVE, Flag.LOOK)
    }

    override fun canUse(): Boolean {
        val target = mob.target
        return target != null && target.isAlive
    }

    override fun start() {
        attackTime = 0
    }

    override fun stop() {
        attackTime = 0
    }

    override fun tick() {
        val target = mob.target ?: return
        mob.lookControl.setLookAt(target, 30.0f, 30.0f)

        attackTime++

        if (attackTime >= 20 && attackTime < 40) {
            // Charge effect
            if (mob.level() is ServerLevel) {
                val serverLevel = mob.level() as ServerLevel
                val vec = mob.eyePosition.add(mob.getViewVector(1.0f).scale(0.5))
                serverLevel.sendParticles(ParticleTypes.END_ROD, vec.x, vec.y, vec.z, 5, 0.2, 0.2, 0.2, 0.01)
            }
        } else if (attackTime >= 40) {
            // Fire beam
            if (attackTime % 2 == 0) {
                if (mob.level() is ServerLevel) {
                    val serverLevel = mob.level() as ServerLevel
                    val start = mob.eyePosition
                    val end = target.eyePosition
                    val dir = end.subtract(start).normalize()

                    for (i in 0..10) {
                        val pos = start.add(dir.scale(i.toDouble()))
                        serverLevel.sendParticles(ParticleTypes.SONIC_BOOM, pos.x, pos.y, pos.z, 1, 0.0, 0.0, 0.0, 0.0)
                    }

                    target.hurt(mob.damageSources().mobAttack(mob), 5.0f)
                }
            }
            if (attackTime >= 60) {
                attackTime = 0 // Reset or cooldown
            }
        }
    }
}
