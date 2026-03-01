package ItsGoated.mackackos_info_getter;

import net.minecraft.network.FriendlyByteBuf;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.network.NetworkEvent;
import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.InetAddress;
import java.nio.charset.StandardCharsets;
import java.util.function.Supplier;

public class PacketDamageInfo {
    private final String  playerName;
    private final float   damage;
    private final float   healthLeft;
    private final boolean didDie;

    public PacketDamageInfo(String playerName, float damage, float healthLeft, boolean didDie) {
        this.playerName = playerName;
        this.damage     = damage;
        this.healthLeft = healthLeft;
        this.didDie     = didDie;
    }

    public void encode(FriendlyByteBuf buf) {
        buf.writeUtf(playerName);
        buf.writeFloat(damage);
        buf.writeFloat(healthLeft);
        buf.writeBoolean(didDie);
    }

    public static PacketDamageInfo decode(FriendlyByteBuf buf) {
        return new PacketDamageInfo(
                buf.readUtf(),
                buf.readFloat(),
                buf.readFloat(),
                buf.readBoolean()
        );
    }

    private static DatagramSocket udpSocket = null;
    private static final int SERVER_PORT = 5005;
    private static InetAddress serverAddress = null;

    @SuppressWarnings("CallToPrintStackTrace")
    public static synchronized void sendUdpMessage(String message) {
        try {
            if (udpSocket == null) {
                udpSocket = new DatagramSocket();
                serverAddress = InetAddress.getByName("127.0.0.1");
                System.out.println("[UDP INIT - DMG] Socket created.");
            }

            byte[] buffer = message.getBytes(StandardCharsets.UTF_8);
            DatagramPacket packet = new DatagramPacket(buffer, buffer.length, serverAddress, SERVER_PORT);
            udpSocket.send(packet);
            System.out.println("[UDP SEND - DMG] Sent: " + message);

        } catch (Exception e) {
            System.err.println("[UDP SEND ERROR - DMG] Failed to send: " + message + " | " + e.getMessage());
            // If the socket is closed or broken, null it out so it can be re-created
            if (udpSocket != null) {
                udpSocket.close();
                udpSocket = null;
            }
        }
    }

    public static void handle(PacketDamageInfo pkt, Supplier<NetworkEvent.Context> ctxSupplier) {
        NetworkEvent.Context ctx = ctxSupplier.get();
        ctx.enqueueWork(() -> {
            DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> {
                System.out.println("[CLIENT PACKET HANDLER] Received packet for: " + pkt.playerName);
                String message;
                if (pkt.didDie) {
                    message = String.format("DMG:%s,%.1f,%.1f", pkt.playerName, pkt.damage, 0.0f);
                } else {
                    message = String.format("DMG:%s,%.1f,%.1f", pkt.playerName, pkt.damage, pkt.healthLeft);
                }
                sendUdpMessage(message);
            });
        });
        ctx.setPacketHandled(true);
    }

}
