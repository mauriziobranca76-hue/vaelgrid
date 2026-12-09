package it.gdr.tavolo;

import android.app.Activity;
import android.content.ContentValues;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.provider.MediaStore;
import android.util.Base64;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.File;
import java.io.FileOutputStream;
import java.io.OutputStream;

/** Vaelgrid: mostra la pagina offline (assets/index.html) in una WebView a tutto schermo. */
public class MainActivity extends Activity {
    private WebView web;
    private Server server;
    private ValueCallback<Uri[]> sceltaFile;
    private static final int SCEGLI_FILE = 1;

    @Override
    protected void onCreate(Bundle stato) {
        super.onCreate(stato);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);           // salvataggio automatico (localStorage)
        s.setAllowFileAccess(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        web.addJavascriptInterface(new Ponte(), "AndroidApp");
        web.setWebViewClient(new WebViewClient());
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (sceltaFile != null) sceltaFile.onReceiveValue(null);
                sceltaFile = cb;
                Intent i = new Intent(Intent.ACTION_GET_CONTENT);
                i.addCategory(Intent.CATEGORY_OPENABLE);
                i.setType("*/*");
                try { startActivityForResult(Intent.createChooser(i, "Scegli la partita"), SCEGLI_FILE); }
                catch (Exception e) { sceltaFile = null; return false; }
                return true;
            }
        });
        setContentView(web);
        // il tablet fa da Master: gli altri dispositivi della stessa rete aprono l'indirizzo mostrato nel pannello
        server = new Server(getAssets(), getFilesDir());
        boolean ok = server.apri();
        if (stato != null) web.restoreState(stato);
        else web.loadUrl(ok ? "http://127.0.0.1:" + Server.PORTA + "/" : "file:///android_asset/index.html");
    }

    @Override
    protected void onActivityResult(int req, int res, Intent data) {
        if (req == SCEGLI_FILE && sceltaFile != null) {
            Uri[] r = (res == RESULT_OK && data != null && data.getData() != null) ? new Uri[]{data.getData()} : null;
            sceltaFile.onReceiveValue(r);
            sceltaFile = null;
        }
    }

    @Override
    protected void onDestroy() { if (server != null) server.chiudi(); super.onDestroy(); }

    @Override
    protected void onSaveInstanceState(Bundle out) { super.onSaveInstanceState(out); web.saveState(out); }

    @Override
    public void onBackPressed() { if (web.canGoBack()) web.goBack(); else super.onBackPressed(); }

    /** Metodi chiamati dalla pagina: salva un file nella cartella Download. */
    class Ponte {
        @JavascriptInterface
        public boolean salva(String nome, String mime, String base64) {
            try {
                byte[] dati = Base64.decode(base64, Base64.DEFAULT);
                if (Build.VERSION.SDK_INT >= 29) {
                    ContentValues v = new ContentValues();
                    v.put(MediaStore.Downloads.DISPLAY_NAME, nome);
                    v.put(MediaStore.Downloads.MIME_TYPE, mime);
                    Uri u = getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, v);
                    if (u == null) return false;
                    try (OutputStream o = getContentResolver().openOutputStream(u)) { o.write(dati); }
                } else {
                    File d = getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS);
                    try (FileOutputStream o = new FileOutputStream(new File(d, nome))) { o.write(dati); }
                }
                return true;
            } catch (Exception e) { return false; }
        }
    }
}
