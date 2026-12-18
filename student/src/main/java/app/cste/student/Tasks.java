package app.cste.student;

import android.content.SharedPreferences;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

final class Tasks {
    final SharedPreferences prefs;
    private final JSONArray data;

    Tasks(SharedPreferences prefs) {
        this.prefs = prefs;
        JSONArray list;
        try {
            list = new JSONArray(prefs.getString("tasks", "[]"));
        } catch (JSONException e) {
            list = new JSONArray();
        }
        data = list;
    }

    int size() { return data.length(); }
    String title(int i) { return data.optJSONObject(i).optString("title"); }
    boolean done(int i) { return data.optJSONObject(i).optBoolean("done"); }
    int completed() {
        int count = 0;
        for (int i=0; i<size(); i++) if (done(i)) count++;
        return count;
    }

    void add(String title) {
        if (size() >= 100 || Study.clean(title).isEmpty()) return;
        try { data.put(new JSONObject().put("title", Study.clean(title))); }
        catch (JSONException e) { throw new IllegalStateException(e); }
        save();
    }

    void toggle(int i) {
        try { data.optJSONObject(i).put("done", !done(i)); }
        catch (JSONException e) { throw new IllegalStateException(e); }
        save();
    }

    void remove(int i) { data.remove(i); save(); }
    private void save() { prefs.edit().putString("tasks", data.toString()).apply(); }
}
