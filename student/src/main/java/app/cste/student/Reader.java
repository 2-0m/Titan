package app.cste.student;

import android.app.*;
import android.graphics.*;
import android.graphics.pdf.PdfRenderer;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.view.*;
import android.widget.*;
import java.util.concurrent.*;

final class Reader {
    private final Activity host;
    private final Dialog dialog;
    private final ImageView image;
    private final Button previous, next;
    private final TextView counter;
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private final Uri uri;
    private boolean closed;
    private int index;

    Reader(Activity activity,Uri document) {
        host=activity;
        uri=document;
        dialog=new Dialog(host,android.R.style.Theme_Material_NoActionBar);
        LinearLayout panel=new LinearLayout(host);
        panel.setOrientation(LinearLayout.VERTICAL);
        panel.setBackgroundColor(0xff112827);
        counter=new TextView(host);
        counter.setTextColor(Color.WHITE);
        counter.setGravity(Gravity.CENTER);
        panel.addView(counter,-1,-2);
        image=new ImageView(host);
        image.setContentDescription(host.getString(R.string.reader));
        panel.addView(image,new LinearLayout.LayoutParams(-1,0,1));
        LinearLayout bar=new LinearLayout(host);
        panel.addView(bar,-1,-2);
        previous=control(bar,R.string.prev,()->show(index-1));
        next=control(bar,R.string.after,()->show(index+1));
        control(bar,R.string.close,this::close);
        dialog.setContentView(panel);
        dialog.setOnDismissListener(d->close());
        dialog.show();
        show(0);
    }

    private Button control(LinearLayout parent,int title,Runnable action) {
        Button b=new Button(dialog.getContext());
        b.setText(title);
        b.setOnClickListener(v->action.run());
        parent.addView(b,new LinearLayout.LayoutParams(0,-2,1));
        return b;
    }

    private void show(int number) {
        previous.setEnabled(false);
        next.setEnabled(false);
        counter.setText(R.string.loading);
        worker.execute(()->{
            try (ParcelFileDescriptor fd=host.getContentResolver().openFileDescriptor(uri,"r");
                 PdfRenderer pdf=new PdfRenderer(fd);
                 PdfRenderer.Page page=pdf.openPage(number)) {
                int count=pdf.getPageCount();
                float scale=1800f/Math.max(page.getWidth(),page.getHeight());
                Bitmap pixels=Bitmap.createBitmap(Math.max(1,Math.round(page.getWidth()*scale)),
                        Math.max(1,Math.round(page.getHeight()*scale)),Bitmap.Config.ARGB_8888);
                pixels.eraseColor(Color.WHITE);
                page.render(pixels,null,null,PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY);
                host.runOnUiThread(()->{
                    if(closed) return;
                    index=number;
                    image.setImageBitmap(pixels);
                    counter.setText(host.getString(R.string.page,index+1,count));
                    previous.setEnabled(index>0);
                    next.setEnabled(index+1<count);
                });
            } catch (Exception e) {
                host.runOnUiThread(()->{
                    if(!closed) {
                        image.setImageDrawable(null);
                        counter.setText(R.string.failed);
                    }
                });
            }
        });
    }

    void close() {
        if(closed) return;
        closed=true;
        dialog.dismiss();
        worker.shutdownNow();
        image.setImageDrawable(null);
    }
}
