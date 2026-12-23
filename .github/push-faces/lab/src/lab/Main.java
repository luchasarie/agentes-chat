package lab; import lab.push.R;
import android.app.*; import android.content.*; import android.content.pm.*; import android.graphics.*; import android.graphics.drawable.Icon; import android.os.*;
public class Main extends Activity {
  static int n = 0;
  @Override public void onCreate(Bundle b) {
    super.onCreate(b);
    NotificationManager nm = getSystemService(NotificationManager.class);
    nm.createNotificationChannel(new NotificationChannel("c", "Mensagens", NotificationManager.IMPORTANCE_HIGH));
    String set = getIntent().getStringExtra("set");
    if (set != null) {
      post(set, "ana", "Ana Prado", "Padaria do Zé", "Consegue olhar a proposta antes das 15h?", R.drawable.ana);
      post(set, "maria", "Maria Fernanda de Souza", "Estúdio Aurora", "Fechei com o cliente, começamos na segunda.", R.drawable.maria);
      post(set, "luma", "Luma", "Estúdio Aurora", "Precisa da sua aprovação\nEnviar o e-mail para 42 clientes", R.drawable.luma);
    }
    finish();
  }
  Icon round(int r) {
    Bitmap s = BitmapFactory.decodeResource(getResources(), r); Bitmap o = Bitmap.createBitmap(192, 192, Bitmap.Config.ARGB_8888);
    Bitmap q = Bitmap.createScaledBitmap(s, 192, 192, true); Paint p = new Paint(3); p.setShader(new BitmapShader(q, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP));
    new Canvas(o).drawCircle(96, 96, 96, p); return Icon.createWithBitmap(o);
  }
  void post(String set, String id, String name, String ws, String text, int face) {
    String key = set + ":" + id; Icon icon = round(face);
    boolean group = set.startsWith("group");
    String first = name.split(" ")[0];
    String label = set.equals("title") ? name + " · " + ws : set.equals("first") ? first + " · " + ws : set.equals("ws-first") ? ws + " · " + name : ws;
    Person p = new Person.Builder().setKey(key).setName(group ? name : label).setIcon(icon).build();
    Person me = new Person.Builder().setName("Eu").build();
    Intent open = new Intent(this, Main.class).setAction(Intent.ACTION_MAIN);
    getSystemService(ShortcutManager.class).pushDynamicShortcut(new ShortcutInfo.Builder(this, key).setShortLabel(label).setLongLived(true).setPerson(p).setIcon(icon).setIntent(open).setLocusId(new LocusId(key)).build());
    Notification.MessagingStyle st = new Notification.MessagingStyle(me).setGroupConversation(group).addMessage(new Notification.MessagingStyle.Message(text, System.currentTimeMillis(), p));
    if (group) st.setConversationTitle(ws);
    Notification.Builder nb = new Notification.Builder(this, "c").setSmallIcon(R.drawable.mark).setColor(0xff1a6dff).setContentTitle(label).setContentText(text).setStyle(st).setShortcutId(key).setLocusId(new LocusId(key)).setContentIntent(PendingIntent.getActivity(this, 0, open, PendingIntent.FLAG_IMMUTABLE));
    getSystemService(NotificationManager.class).notify(key, 0, nb.build());
  }
}
