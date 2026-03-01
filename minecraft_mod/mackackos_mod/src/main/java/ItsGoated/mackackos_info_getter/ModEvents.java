package ItsGoated.mackackos_info_getter;

import net.minecraft.world.entity.player.Player;
import net.minecraftforge.event.entity.living.LivingDamageEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.PacketDistributor;
import static java.lang.Math.round;
import net.minecraftforge.event.entity.living.LivingEvent;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

public class ModEvents {

    private final Map<UUID, Float> lastKnownHealth = new HashMap<>();

    @SubscribeEvent
    public void getDamage(LivingDamageEvent event) {
        if (event.getEntity() instanceof Player player) {

            if (player.level().isClientSide()) {
                return;
            }

            String name = player.getName().getString();
            float dmgReceived = event.getAmount();
            float actualHP = player.getHealth();
            float hpLeft = actualHP - dmgReceived;
            boolean didDie = (hpLeft <= 0.0);
            hpLeft = round(hpLeft);

            PacketDamageInfo packet = new PacketDamageInfo(name, dmgReceived, hpLeft, didDie);
            System.out.println("[SERVER SENDING PACKET] To all players. Damage for: " + name);

            for (ServerPlayer serverPlayer : player.getServer().getPlayerList().getPlayers()) {
                Mackackos_info_getter.INSTANCE.send(PacketDistributor.PLAYER.with(() -> serverPlayer), packet);
            }
        }
    }

    @SubscribeEvent
    public void getHealth(LivingEvent.LivingTickEvent event) {


        if (event.getEntity().level().isClientSide() || !(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }

        UUID playerUUID = player.getUUID();
        float currentHealth = player.getHealth();
        float lastHealth = lastKnownHealth.getOrDefault(playerUUID, currentHealth);

        if (Math.abs(currentHealth - lastHealth) > 0.1f) {
            lastKnownHealth.put(playerUUID, currentHealth);

            String name = player.getName().getString();
            float maxHealth = player.getMaxHealth();
            PacketHealthInfo packet = new PacketHealthInfo(name, currentHealth, maxHealth);

            System.out.println("[SERVER SENDING HEALTH] For: " + name + " Health: " + currentHealth);

            for (ServerPlayer receiver : player.getServer().getPlayerList().getPlayers()) {
                Mackackos_info_getter.INSTANCE.send(PacketDistributor.PLAYER.with(() -> receiver), packet);
            }

            System.out.println("[SERVER HEALTH UPDATE] Sent health for " + name + ": " + currentHealth + "/" + maxHealth);
        }
    }




}
