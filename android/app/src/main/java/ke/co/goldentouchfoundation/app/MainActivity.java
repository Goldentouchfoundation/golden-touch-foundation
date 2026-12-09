package ke.co.goldentouchfoundation.app;

import android.app.Activity;
import android.os.Bundle;
import android.os.Build;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceError;
import android.webkit.WebSettings;
import android.webkit.ValueCallback;
import android.content.Intent;
import android.net.Uri;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.TextView;
import android.webkit.ServiceWorkerController;

public class MainActivity extends Activity {
  private static final String HOME = "https://goldentouchfoundation.co.ke/admin/";
  private static final int FILE_CHOOSER_REQUEST = 4107;
  private WebView web;
  private ValueCallback<Uri[]> pendingFileCallback;
  private FrameLayout root;
  private LinearLayout loadingPanel;
  private ProgressBar progress;
  private TextView loadingText;
  private TextView retryButton;
  private boolean pageCommitted = false;

  private GradientDrawable rounded(int color, int radius) {
    GradientDrawable d = new GradientDrawable();
    d.setColor(color);
    d.setCornerRadius(radius);
    return d;
  }

  private TextView text(String value, int size, int color) {
    TextView t = new TextView(this);
    t.setText(value);
    t.setTextSize(size);
    t.setTextColor(color);
    t.setGravity(Gravity.CENTER);
    return t;
  }

  private void showLoading(String message) {
    if (loadingPanel == null) return;
    loadingText.setText(message);
    progress.setVisibility(View.VISIBLE);
    retryButton.setVisibility(View.GONE);
    loadingPanel.setVisibility(View.VISIBLE);
  }

  private void showFailure(String message) {
    if (pageCommitted || loadingPanel == null) return;
    loadingText.setText(message);
    progress.setVisibility(View.GONE);
    retryButton.setVisibility(View.VISIBLE);
    loadingPanel.setVisibility(View.VISIBLE);
  }

  private void hideLoading() {
    pageCommitted = true;
    if (loadingPanel != null) loadingPanel.setVisibility(View.GONE);
  }

  private void buildScreen() {
    root = new FrameLayout(this);
    web = new WebView(this);
    web.setBackgroundColor(Color.WHITE);
    root.addView(web, new FrameLayout.LayoutParams(
      ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

    loadingPanel = new LinearLayout(this);
    loadingPanel.setOrientation(LinearLayout.VERTICAL);
    loadingPanel.setGravity(Gravity.CENTER);
    loadingPanel.setPadding(36, 36, 36, 36);
    loadingPanel.setBackgroundColor(Color.rgb(250, 248, 252));

    TextView brand = text("GOLDEN TOUCH", 25, Color.rgb(55, 37, 91));
    brand.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
    loadingPanel.addView(brand);

    TextView subtitle = text("FOUNDATION ADMINISTRATION", 12, Color.rgb(119, 99, 137));
    subtitle.setPadding(0, 8, 0, 26);
    loadingPanel.addView(subtitle);

    progress = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
    progress.setIndeterminate(true);
    LinearLayout.LayoutParams pp = new LinearLayout.LayoutParams(
      ViewGroup.LayoutParams.MATCH_PARENT, 8);
    pp.setMargins(28, 0, 28, 24);
    loadingPanel.addView(progress, pp);

    loadingText = text("Connecting securely…", 15, Color.rgb(76, 43, 112));
    loadingPanel.addView(loadingText);

    retryButton = text("RETRY", 15, Color.WHITE);
    retryButton.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
    retryButton.setPadding(30, 14, 30, 14);
    retryButton.setBackground(rounded(Color.rgb(76, 43, 112), 48));
    retryButton.setVisibility(View.GONE);
    LinearLayout.LayoutParams rp = new LinearLayout.LayoutParams(
      ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
    rp.setMargins(0, 24, 0, 0);
    loadingPanel.addView(retryButton, rp);
    retryButton.setOnClickListener(v -> loadAdmin());

    FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(
      ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT);
    root.addView(loadingPanel, lp);
    setContentView(root);
  }

  private void loadAdmin() {
    pageCommitted = false;
    showLoading("Connecting securely…");
    if (web != null) web.loadUrl(HOME);
  }

  private void showStartupError() {
    TextView message = text("Golden Touch could not start its in-app browser. Please update Android System WebView and Google Chrome, then try again. Tap here to open the website in your browser.", 16, Color.rgb(76, 43, 112));
    message.setPadding(36, 48, 36, 48);
    message.setOnClickListener(v -> startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(HOME))));
    setContentView(message);
  }

  @Override public void onCreate(Bundle state) {
    super.onCreate(state);
    try {
    getWindow().setStatusBarColor(Color.rgb(76, 43, 112));
    getWindow().setNavigationBarColor(Color.rgb(56, 32, 79));
    buildScreen();

    // Keep normal WebView and service-worker caching. Never wipe the cache at launch.
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
      ServiceWorkerController.getInstance().getServiceWorkerWebSettings()
        .setCacheMode(WebSettings.LOAD_DEFAULT);
    }

    WebSettings settings = web.getSettings();
    settings.setJavaScriptEnabled(true);
    settings.setDomStorageEnabled(true);
    settings.setDatabaseEnabled(true);
    settings.setLoadsImagesAutomatically(true);
    settings.setCacheMode(WebSettings.LOAD_DEFAULT);
    settings.setSupportZoom(false);
    settings.setAllowFileAccess(false);
    settings.setAllowContentAccess(true);
    settings.setJavaScriptCanOpenWindowsAutomatically(false);
    settings.setSupportMultipleWindows(false);

    web.setWebChromeClient(new WebChromeClient() {
      @Override public void onProgressChanged(WebView view, int newProgress) {
        if (newProgress >= 70 && !pageCommitted) {
          loadingText.setText("Preparing your secure workspace…");
        }
      }

      @Override public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback,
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
      @Override public void onPageStarted(WebView view, String url, android.graphics.Bitmap favicon) {
        if (!pageCommitted) showLoading("Connecting securely…");
      }

      @Override public void onPageCommitVisible(WebView view, String url) {
        hideLoading();
      }

      @Override public void onPageFinished(WebView view, String url) {
        hideLoading();
      }

      @Override public void onReceivedError(WebView view, WebResourceRequest request,
                                            WebResourceError error) {
        if (request.isForMainFrame() && !pageCommitted) {
          showFailure("Connection is taking too long. Check your internet and tap retry.");
        }
      }

      @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
        Uri uri = request.getUrl();
        if ("goldentouchfoundation.co.ke".equalsIgnoreCase(uri.getHost()) ||
            "www.goldentouchfoundation.co.ke".equalsIgnoreCase(uri.getHost())) return false;
        startActivity(new Intent(Intent.ACTION_VIEW, uri));
        return true;
      }

      @Override public boolean shouldOverrideUrlLoading(WebView view, String url) {
        Uri uri = Uri.parse(url);
        if ("goldentouchfoundation.co.ke".equalsIgnoreCase(uri.getHost()) ||
            "www.goldentouchfoundation.co.ke".equalsIgnoreCase(uri.getHost())) return false;
        startActivity(new Intent(Intent.ACTION_VIEW, uri));
        return true;
      }
    });

    loadAdmin();
    } catch (RuntimeException startupError) {
      showStartupError();
    }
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
