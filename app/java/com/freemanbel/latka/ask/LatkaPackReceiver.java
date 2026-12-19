package com.freemanbel.latka.ask;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

/**
 * Discovery receiver for AnySoftKeyboard.
 *
 * <p>AnySoftKeyboard finds language packs by querying for the
 * {@code com.menny.android.anysoftkeyboard.KEYBOARD} action and reading the
 * {@code com.menny.android.anysoftkeyboard.keyboards} meta-data of every
 * matching receiver. No broadcast is ever delivered here, but the class has to
 * exist and be instantiable.
 */
public class LatkaPackReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context context, Intent intent) {
        // No-op: this component exists only to advertise the pack.
    }
}
