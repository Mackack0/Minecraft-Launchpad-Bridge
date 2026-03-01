package ItsGoated.mackackos_info_getter;

import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.InetAddress;
import java.net.SocketException;
import java.io.IOException;
import java.nio.charset.StandardCharsets;

public class ClientTickHandler {
    private DatagramSocket udpSocket;
    private InetAddress    serverAddress;
    private final int      serverPort = 5005;

    public ClientTickHandler() {
        try {
            this.udpSocket = new DatagramSocket();
            this.serverAddress = InetAddress.getByName("127.0.0.1");
            System.out.println("[UDP INIT] Socket UDP created for sending to " + serverAddress + ":" + serverPort);

        } catch (SocketException | java.net.UnknownHostException e) {
            System.err.println("[UDP INIT ERROR] Could not create UDP socket or resolve address:");
            e.printStackTrace();
            this.udpSocket = null;
        }
    }

    private void sendUdpMessage(String message) {
        if (this.udpSocket == null || this.serverAddress == null) {
             System.err.println("[UDP SEND SKIP] Socket not initialized.");
            return;
        }
        try {
            System.out.println("[UDP SEND] Attempting to send: " + message);
            byte[] buffer = message.getBytes(StandardCharsets.UTF_8);
            DatagramPacket packet = new DatagramPacket(buffer, buffer.length, this.serverAddress, this.serverPort);
            this.udpSocket.send(packet);

        } catch (IOException e) {
            System.err.println("[UDP SEND ERROR] Failed to send message: " + message);
            e.printStackTrace();
        }

    }

    private int tickCounter = 0;

    @SubscribeEvent
    public void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase == TickEvent.Phase.END) {
            tickCounter++;

            if (tickCounter >= 1) { // 60 ticks = 3 seconds
                tickCounter  = 0;

                Player localPlayer = Minecraft.getInstance().player;
                if (localPlayer == null || localPlayer.level() == null) {
                    return;
                }

                Level level = localPlayer.level();
                for (Player player : level.players()) {
                    String name = player.getName().getString();

                    BlockPos pos      = player.blockPosition();
                    float yaw         = player.getYRot();
                    String posMessage = String.format("POS:%s,%d,%d,%d,%.1f", name, pos.getX(), pos.getY(), pos.getZ(), yaw);
                    sendUdpMessage(posMessage);

                    int xpLevel      = player.experienceLevel;
                    float xpProgress = player.experienceProgress;
                    String xpMessage = String.format("XP:%s,%d,%.2f", name, xpLevel, xpProgress);
                    sendUdpMessage(xpMessage);

                    int hunger       = player.getFoodData().getFoodLevel();
                    float saturation = player.getFoodData().getSaturationLevel();
                    String hungerMsg = String.format("HUNGER:%s,%d,%.1f", name, hunger, saturation);
                    sendUdpMessage(hungerMsg);
                }
            }
        }
    }
}