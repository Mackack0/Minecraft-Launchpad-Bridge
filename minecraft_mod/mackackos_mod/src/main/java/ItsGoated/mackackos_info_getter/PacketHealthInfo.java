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

public class PacketHealthInfo {
    private final String playerName;
    private final float  currentHealth;
    private final float  maxHealth;

    public PacketHealthInfo(String playerName, float currentHealth, float maxHealth) {
        this.playerName    = playerName;
        this.currentHealth = currentHealth;
        this.maxHealth     = maxHealth;
    }

    public void encode(FriendlyByteBuf buf) {
        buf.writeUtf(playerName);
        buf.writeFloat(currentHealth);
        buf.writeFloat(maxHealth);
    }

    public static PacketHealthInfo decode(FriendlyByteBuf buf) {
        return new PacketHealthInfo(
                buf.readUtf(),
                buf.readFloat(),
                buf.readFloat()
        );
    }

    //Same as PacketDamageInfo
    private static DatagramSocket udpSocket = null;
    private static final int SERVER_PORT = 5005;
    private static InetAddress serverAddress = null;

    @SuppressWarnings("CallToPrintStackTrace")
    public static synchronized void sendUdpMessage(String message) {
        try {
            if (udpSocket == null) {
                udpSocket = new DatagramSocket();
                serverAddress = InetAddress.getByName("127.0.0.1");
                System.out.println("[UDP INIT - HP] Socket created.");
            }

            byte[] buffer = message.getBytes(StandardCharsets.UTF_8);
            DatagramPacket packet = new DatagramPacket(buffer, buffer.length, serverAddress, SERVER_PORT);
            udpSocket.send(packet);
            System.out.println("[UDP SEND - HP] Sent: " + message);

        } catch (Exception e) {
            System.err.println("[UDP SEND ERROR - HP] Failed to send: " + message + " | " + e.getMessage());
            if (udpSocket != null) {
                udpSocket.close();
                udpSocket = null;
            }
        }
    }

    public static void handle(PacketHealthInfo pkt, Supplier<NetworkEvent.Context> ctxSupplier) {
        NetworkEvent.Context ctx = ctxSupplier.get();
        ctx.enqueueWork(() -> {
            DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> {
                System.out.println("[CLIENT PACKET HANDLER] Received packet for: " + pkt.playerName);
                String message = String.format("HEALTH:%s,%.1f,%.1f", pkt.playerName, pkt.currentHealth, pkt.maxHealth);
                sendUdpMessage(message);
            });
        });
        ctx.setPacketHandled(true);
    }

}
