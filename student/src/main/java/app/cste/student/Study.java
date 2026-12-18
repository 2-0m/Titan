package app.cste.student;

import java.util.Calendar;

final class Study {
    static final int INTRO=-2, LOGIN=-1, HOME=0, LIBRARY=1, PLAN=2, PREP=3, NEWS=4, AI=5, ACCOUNT=6;

    static int back(int page) {
        if (page == LOGIN) return INTRO;
        if (page == HOME || page == INTRO) return page;
        return HOME;
    }

    static String clean(String value) {
        return value.trim().replaceAll("\\s+", " ");
    }

    static Calendar weekStart(Calendar now) {
        Calendar first = (Calendar) now.clone();
        first.add(Calendar.DAY_OF_MONTH, -(first.get(Calendar.DAY_OF_WEEK) % 7));
        return first;
    }
}
