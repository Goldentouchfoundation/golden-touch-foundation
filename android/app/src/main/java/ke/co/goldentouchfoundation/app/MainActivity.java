package ke.co.goldentouchfoundation.app;

import android.app.Activity;
import android.os.Bundle;
import android.os.Build;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.ValueCallback;
import android.content.Intent;
import android.net.Uri;
import android.graphics.Color;
import android.webkit.ServiceWorkerController;

public class MainActivity extends Activity {
  private static final String HOME = "https://goldentouchfoundation.co.ke/admin/?native_app_version=4";
  private static final int FILE_CHOOSER_REQUEST = 4107;
  private WebView web;
  private ValueCallback<Uri[]> pendingFileCallback;

  @Override public void onCreate(Bundle state) {
    super.onCreate(state);
    getWindow().setStatusBarColor(Color.rgb(76,43,112));
    getWindow().setNavigationBarColor(Color.rgb(56,32,79));

    // Always fetch the current admin website instead of restoring an older WebView snapshot.
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
      ServiceWorkerController.getInstance().getServiceWorkerWebSettings()
        .setCacheMode(WebSettings.LOAD_NO_CACHE);
    }

    web = new WebView(this);
    web.clearCache(true);
    web.clearHistory();
    web.setBackgroundColor(Color.WHITE);
    WebSettings settings = web.getSettings();
    settings.setJavaScriptEnabled(true);
    settings.setDomStorageEnabled(true);
    settings.setDatabaseEnabled(true);
    settings.setLoadsImagesAutomatically(true);
    settings.setCacheMode(WebSettings.LOAD_NO_CACHE);
    settings.setSupportZoom(false);
    settings.setAllowFileAccess(false);
    settings.setAllowContentAccess(true);

    web.setWebChromeClient(new WebChromeClient() {
      @Override
      public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback,
                                       FileChooserParams params) {
        if (pendingFileCallback != null) pendingFileCallback.onReceiveValue(null);
        pendingFileCallback = callback;
        Intent picker = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        picker.addCategory(Intent.CATEGORY_OPENABLE);
        picker.setType("image/*");
        picker.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
        try {
          startActivityForResult(Intent.createChooser(picker, "Choose article photo"),
                                 FILE_CHOOSER_REQUEST);
        } catch (Exception error) {
          pendingFileCallback = null;
          callback.onReceiveValue(null);
          return false;
        }
        return true;
      }
    });

    web.setWebViewClient(new WebViewClient() {
      @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
        Uri uri = request.getUrl();
        if ("goldentouchfoundation.co.ke".equalsIgnoreCase(uri.getHost()) ||
            "www.goldentouchfoundation.co.ke".equalsIgnoreCase(uri.getHost())) return false;
        startActivity(new Intent(Intent.ACTION_VIEW, uri));
        return true;
      }
    });
    setContentView(web);
    web.loadUrl(HOME);
  }

  @Override protected void onActivityResult(int requestCode, int resultCode, Intent data) {
    super.onActivityResult(requestCode, resultCode, data);
    if (requestCode == FILE_CHOOSER_REQUEST && pendingFileCallback != null) {
      Uri[] results = null;
      if (resultCode == RESULT_OK && data != null && data.getData() != null) {
        results = new Uri[] { data.getData() };
      }
      pendingFileCallback.onReceiveValue(results);
      pendingFileCallback = null;
    }
  }

  @Override protected void onSaveInstanceState(Bundle out) {
    // Deliberately do not save WebView page state; launch always fetches current admin site.
    super.onSaveInstanceState(out);
  }

  @Override public void onBackPressed() {
    if (web != null && web.canGoBack()) web.goBack();
    else super.onBackPressed();
  }

  @Override protected void onDestroy() {
    if (pendingFileCallback != null) {
      pendingFileCallback.onReceiveValue(null);
      pendingFileCallback = null;
    }
    if (web != null) {
      web.stopLoading();
      web.destroy();
      web = null;
    }
    super.onDestroy();
  }
}
