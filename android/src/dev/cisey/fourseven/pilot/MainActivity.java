package dev.cisey.fourseven.pilot;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.webkit.*;
import android.widget.FrameLayout;
import android.widget.Toast;
import java.io.*;
import java.nio.ByteBuffer;
import java.nio.charset.CodingErrorAction;
import java.nio.charset.StandardCharsets;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;
import org.json.JSONObject;

/** Single local-only screen, sharing the tested web model and UI. */
public final class MainActivity extends Activity {
    private static final String ORIGIN = "https://appassets.androidplatform.net";
    private static final String ENTRY = ORIGIN + "/assets/index.html";
    private static final int OPEN = 101, SAVE = 102, MAX = 2_000_000;
    private static final Map<String,String> MIME;
    static {
        Map<String,String> m = new HashMap<>();
        m.put("index.html", "text/html"); m.put("app.mjs", "text/javascript");
        m.put("model.mjs", "text/javascript"); m.put("style.css", "text/css");
        m.put("manifest.webmanifest", "application/manifest+json");
        m.put("icons/icon-192.png", "image/png"); m.put("icons/icon-512.png", "image/png");
        m.put("icons/maskable-512.png", "image/png");
        MIME = Collections.unmodifiableMap(m);
    }
    private WebView web;
    private FrameLayout root;
    private volatile int pending;
    private byte[] exportBytes;
    private boolean exportBackup;
    private volatile String focusHabit;

    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        WidgetPreview.ensure(this);
        readWidgetIntent(getIntent());
        root = new FrameLayout(this);
        web = new WebView(this);
        root.addView(web, new FrameLayout.LayoutParams(-1,-1));
        setContentView(root);
        if (Build.VERSION.SDK_INT >= 35) {
            root.setOnApplyWindowInsetsListener((v, insets) -> {
                android.graphics.Insets i = insets.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout() | WindowInsets.Type.ime());
                v.setPadding(i.left,i.top,i.right,i.bottom); return WindowInsets.CONSUMED;
            });
            root.requestApplyInsets();
        }
        theme(false);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setAllowFileAccessFromFileURLs(false);
        s.setAllowUniversalAccessFromFileURLs(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setBlockNetworkLoads(true);
        s.setJavaScriptCanOpenWindowsAutomatically(false);
        s.setSupportMultipleWindows(false);
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest req) {
                return localResource(req.getUrl(),req.getMethod());
            }
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest req) {
                return !req.getUrl().toString().equals(ENTRY);
            }
        });
        web.setWebChromeClient(new WebChromeClient());
        web.addJavascriptInterface(new LocalBridge(), "FourSevenNative");
        web.loadUrl(ENTRY);
    }
    private WebResourceResponse localResource(Uri uri,String method) {
        // No fallback to network, arbitrary paths, redirects, file/content URIs or query strings.
        String path=uri.getEncodedPath();
        if (!"GET".equals(method) || !"https".equals(uri.getScheme()) ||
            !"appassets.androidplatform.net".equals(uri.getEncodedAuthority()) ||
            uri.getEncodedQuery()!=null || path==null || !path.startsWith("/assets/")) return blocked();
        String file=path.substring(8), mime=MIME.get(file);
        if (mime==null) return blocked();
        try {
            Map<String,String> headers=new HashMap<>();
            headers.put("Cache-Control","no-store");
            headers.put("X-Content-Type-Options","nosniff");
            return new WebResourceResponse(mime,mime.startsWith("image/")?null:"UTF-8",200,"OK",headers,getAssets().open(file));
        } catch (IOException e) { return blocked(); }
    }
    private static WebResourceResponse blocked() {
        return new WebResourceResponse("text/plain","UTF-8",403,"Forbidden",Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));
    }
    private boolean active() { return !isFinishing() && !isDestroyed() && web!=null; }
    private void toast(String text) { if(active()) Toast.makeText(this,text,Toast.LENGTH_LONG).show(); }
    private void theme(boolean dark) {
        int color=Color.parseColor(dark?"#141B19":"#F5F5F1");
        root.setBackgroundColor(color);
        getWindow().setStatusBarColor(color); getWindow().setNavigationBarColor(color);
        if(Build.VERSION.SDK_INT>=30) {
            WindowInsetsController controller=getWindow().getInsetsController();
            if(controller!=null) {
                int mask=WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS|WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS;
                controller.setSystemBarsAppearance(dark?0:mask,mask);
            }
        } else {
            int flags=dark?0:View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
            if(Build.VERSION.SDK_INT>=26 && !dark) flags|=View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
            getWindow().getDecorView().setSystemUiVisibility(flags);
        }
    }
    private static String quote(String s) {
        return JSONObject.quote(s).replace("\u2028","\\u2028").replace("\u2029","\\u2029");
    }
    private void callback(String method,String payload) {
        if(active()) web.evaluateJavascript("window."+method+"("+quote(payload)+")",null);
    }
    private void clearExport() { exportBytes=null;exportBackup=false; }
    private void startPicker(int kind,Intent intent) {
        if(!active()) return;
        if(pending!=0) { toast("Bir dosya işlemi zaten açık."); if(kind==OPEN)callback("fourSevenImportCancelled",""); return; }
        pending=kind;
        try { startActivityForResult(intent,kind); }
        catch (ActivityNotFoundException | SecurityException e) {
            pending=0; clearExport(); toast("Dosya seçici açılamadı.");
            if(kind==OPEN) callback("fourSevenImportCancelled","");
        }
    }
    public final class LocalBridge {
        @JavascriptInterface public String appVersion(){
            try{return getPackageManager().getPackageInfo(getPackageName(),0).versionName;}
            catch(android.content.pm.PackageManager.NameNotFoundException e){return "pilot";}
        }
        @JavascriptInterface public boolean publishWidgetSnapshot(String raw){
            boolean ok=WidgetStore.publish(MainActivity.this,raw);
            if(ok)runOnUiThread(()->HabitWidget.refreshAll(MainActivity.this));
            return ok;
        }
        @JavascriptInterface public String beginWidgetSync(){
            return WidgetStore.beginSync(MainActivity.this);
        }
        @JavascriptInterface public boolean acknowledgeWidgetMarks(String revision){
            return WidgetStore.acknowledge(MainActivity.this,revision);
        }
        @JavascriptInterface public void invalidateWidgetSnapshot(){
            WidgetStore.invalidate(MainActivity.this);
            runOnUiThread(()->HabitWidget.refreshAll(MainActivity.this));
        }
        @JavascriptInterface public String takeFocusHabit(){
            String id=focusHabit;focusHabit=null;return id==null?"":id;
        }
        private String exportName;
        private StringBuilder exportBuffer;
        @JavascriptInterface public void themeChanged(boolean dark) { runOnUiThread(()->{if(active())theme(dark);}); }
        @JavascriptInterface public void openBackup() {
            runOnUiThread(()->{
                Intent intent=new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                    .setType("*/*").putExtra(Intent.EXTRA_MIME_TYPES,new String[]{"application/json","text/plain","application/octet-stream"});
                intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                startPicker(OPEN,intent);
            });
        }
        @JavascriptInterface public synchronized boolean beginExport(String name) {
            if(pending!=0 || name==null || !name.matches("4-7-(yedek|kurtarma)-[0-9]{4}-[0-9]{2}-[0-9]{2}\\.json")) return false;
            exportName=name;exportBuffer=new StringBuilder();return true;
        }
        @JavascriptInterface public synchronized boolean exportChunk(String chunk) {
            if(exportBuffer==null || chunk==null || chunk.length()>32768 || exportBuffer.length()+chunk.length()>MAX) {
                exportName=null;exportBuffer=null;return false;
            }
            exportBuffer.append(chunk);return true;
        }
        @JavascriptInterface public synchronized boolean finishExport() {
            if(exportBuffer==null || exportName==null)return false;
            final String name=exportName;
            final byte[] bytes=exportBuffer.toString().getBytes(StandardCharsets.UTF_8);
            exportBuffer=null;exportName=null;
            if(bytes.length>MAX)return false;
            runOnUiThread(()->{
                if(!active())return;
                if(pending!=0){toast("Bir dosya işlemi zaten açık.");return;}
                exportBytes=bytes;exportBackup=name.startsWith("4-7-yedek-");
                Intent intent=new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                    .setType("application/json").putExtra(Intent.EXTRA_TITLE,name);
                intent.addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION);
                startPicker(SAVE,intent);
            });
            return true;
        }
    }
    @Override protected void onActivityResult(int request,int result,Intent data) {
        super.onActivityResult(request,result,data);
        if(request!=OPEN && request!=SAVE)return;
        // No retained URI grants; the user must select again for each action.
        Uri uri = data==null?null:data.getData();
        if (request!=pending || result!=RESULT_OK || uri==null || !"content".equals(uri.getScheme())) {
            pending=0; clearExport();
            if(request==OPEN) callback("fourSevenImportCancelled","");
            else if(result==RESULT_OK){android.util.Log.w("FourSeven","Export interrupted before write");toast("Yedek tamamlanmadı. Yedeği yeniden al ve dosyayı kontrol et.");}
            return;
        }
        if(request==OPEN) {
            new Thread(()->{
                try(InputStream in=getContentResolver().openInputStream(uri)) {
                    if(in==null)throw new IOException("Dosya okunamadı.");
                    ByteArrayOutputStream buffer=new ByteArrayOutputStream();
                    byte[] chunk=new byte[8192]; int n;
                    while((n=in.read(chunk))!=-1) {
                        if(buffer.size()+n>MAX)throw new IOException("Yedek 2 MB sınırını aşıyor.");
                        buffer.write(chunk,0,n);
                    }
                    String text=StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT)
                      .onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(buffer.toByteArray())).toString();
                    runOnUiThread(()->sendImportChunk(text,0));
                } catch(Exception e) {
                    runOnUiThread(()->{pending=0;callback("fourSevenImportCancelled","Yedek okunamadı veya 2 MB sınırını aşıyor.");});
                }
            },"backup-read").start();
        } else {
            byte[] bytes=exportBytes;final boolean backup=exportBackup; clearExport();
            if(bytes==null){pending=0;android.util.Log.w("FourSeven","Export bytes unavailable");toast("Yedek tamamlanmadı. Yedeği yeniden al ve dosyayı kontrol et.");return;}
            new Thread(()->{
                boolean ok=false;
                try(OutputStream out=getContentResolver().openOutputStream(uri,"wt")){
                    if(out==null)throw new IOException();out.write(bytes);out.flush();ok=true;
                } catch(Exception e) { ok=false; }
                final boolean saved=ok;
                runOnUiThread(()->{pending=0;if(saved&&backup&&active())web.evaluateJavascript("window.fourSevenExportSaved()",null);toast(saved?"Yedek kaydedildi.":"Yedek yazılamadı. Tekrar dene.");});
            },"backup-write").start();
        }
    }
    private void sendImportChunk(String text,int offset) {
        if(!active()){pending=0;return;}
        if(offset>=text.length()){
            pending=0;web.evaluateJavascript("window.fourSevenImportFinished()",null);return;
        }
        int end=Math.min(text.length(),offset+32768);
        // Keep surrogate pairs intact when quoting a chunk for JavaScript.
        if(end<text.length() && Character.isHighSurrogate(text.charAt(end-1)))end--;
        final int next=end;
        web.evaluateJavascript("window.fourSevenImportChunk("+quote(text.substring(offset,end))+")",result->{
            if("true".equals(result))sendImportChunk(text,next);
            else {pending=0;callback("fourSevenImportCancelled","Yedek yeniden seçilmeli.");}
        });
    }
    private void readWidgetIntent(Intent intent){
        String id=intent==null?null:intent.getStringExtra("widgetHabitId");
        focusHabit=id!=null&&id.matches("[A-Za-z0-9_-]{1,80}")?id:null;
    }
    @Override protected void onNewIntent(Intent intent){
        super.onNewIntent(intent);setIntent(intent);readWidgetIntent(intent);
        if(web!=null)web.evaluateJavascript("window.fourSevenRefreshDate?.()",null);
    }
    @Override protected void onResume() {
        super.onResume();
        if(web!=null) web.evaluateJavascript("window.fourSevenRefreshDate?.()",null);
    }
    @Override public void onBackPressed() {
        if(web==null){super.onBackPressed();return;}
        web.evaluateJavascript("window.fourSevenBack?.()===true",result->{
            if(!"true".equals(result) && active())finish();
        });
    }
    @Override protected void onDestroy() {
        if(web!=null){web.removeJavascriptInterface("FourSevenNative");root.removeView(web);web.destroy();web=null;}
        clearExport();super.onDestroy();
    }
}
