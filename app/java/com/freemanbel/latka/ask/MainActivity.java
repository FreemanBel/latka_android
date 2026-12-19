package com.freemanbel.latka.ask;

import android.app.Activity;
import android.content.ComponentName;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

/**
 * Small "thank you" screen: explains what the pack is, opens AnySoftKeyboard,
 * links to the project and lets the user hide the launcher icon.
 *
 * <p>Deliberately built without AndroidX: the pack has no other dependencies
 * and the build is a plain aapt2/javac/d8 pipeline.
 */
public class MainActivity extends Activity {
    private static final String ASK_PACKAGE = "com.menny.android.anysoftkeyboard";
    private static final String PROJECT_URL = "https://github.com/FreemanBel/latka_android";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(createContentView());
    }

    private View createContentView() {
        int padding = dp(24);

        LinearLayout content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(padding, padding, padding, padding);

        content.addView(title(getString(R.string.about_title)));
        content.addView(body(getString(R.string.about_description)));
        content.addView(body(getString(R.string.about_usage)));

        Button ask = action(isAnySoftKeyboardInstalled()
                ? getString(R.string.action_open_ask)
                : getString(R.string.action_get_ask));
        ask.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View view) {
                openAnySoftKeyboard();
            }
        });
        content.addView(ask);

        Button project = action(getString(R.string.action_open_project));
        project.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View view) {
                openUrl(PROJECT_URL);
            }
        });
        content.addView(project);

        Button hide = action(getString(R.string.action_hide_icon));
        hide.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View view) {
                hideLauncherIcon();
            }
        });
        content.addView(hide);

        content.addView(body(getString(R.string.about_version, versionName())));

        ScrollView scroll = new ScrollView(this);
        scroll.addView(content);
        return scroll;
    }

    private TextView title(CharSequence text) {
        TextView view = new TextView(this);
        view.setText(text);
        view.setTextSize(24f);
        view.setTypeface(view.getTypeface(), android.graphics.Typeface.BOLD);
        return view;
    }

    private TextView body(CharSequence text) {
        TextView view = new TextView(this);
        view.setText(text);
        view.setTextSize(16f);
        view.setPadding(0, dp(8), 0, dp(8));
        return view;
    }

    private Button action(CharSequence text) {
        Button button = new Button(this);
        button.setText(text);
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT);
        params.topMargin = dp(8);
        button.setLayoutParams(params);
        return button;
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    private boolean isAnySoftKeyboardInstalled() {
        try {
            getPackageManager().getPackageInfo(ASK_PACKAGE, 0);
            return true;
        } catch (PackageManager.NameNotFoundException ignored) {
            return false;
        }
    }

    private void openAnySoftKeyboard() {
        Intent launch = getPackageManager().getLaunchIntentForPackage(ASK_PACKAGE);
        if (launch != null) {
            startActivity(launch);
            return;
        }
        try {
            startActivity(new Intent(Intent.ACTION_VIEW,
                    Uri.parse("market://search?q=" + ASK_PACKAGE)));
        } catch (Exception ignored) {
            openUrl("https://f-droid.org/packages/" + ASK_PACKAGE + "/");
        }
    }

    private void openUrl(String url) {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url)));
        } catch (Exception ignored) {
            Toast.makeText(this, R.string.no_browser, Toast.LENGTH_SHORT).show();
        }
    }

    private void hideLauncherIcon() {
        ComponentName alias = new ComponentName(this, getPackageName() + ".LauncherAlias");
        getPackageManager().setComponentEnabledSetting(
                alias,
                PackageManager.COMPONENT_ENABLED_STATE_DISABLED,
                PackageManager.DONT_KILL_APP);
        Toast.makeText(this, R.string.icon_hidden, Toast.LENGTH_SHORT).show();
        finish();
    }

    private String versionName() {
        try {
            return getPackageManager().getPackageInfo(getPackageName(), 0).versionName;
        } catch (PackageManager.NameNotFoundException ignored) {
            return "?";
        }
    }
}
