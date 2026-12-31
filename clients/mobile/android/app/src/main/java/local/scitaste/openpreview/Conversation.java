package local.scitaste.openpreview;

import java.util.ArrayList;

/** Visible turns only. A provider switch never resumes another provider's private session. */
final class Conversation {
    final ArrayList<String> pairs = new ArrayList<>();
    long version=-1;
    String receiver;
    boolean scoped;

    Conversation(String receiver, boolean scoped) {
        this.receiver = receiver;
        this.scoped = scoped;
    }

    static boolean provider(String id) {
        return "codex".equals(id) || "qwen".equals(id);
    }

    boolean canContinue(String next) {
        return provider(receiver) && provider(next) && !receiver.equals(next)
            && (scoped || !pairs.isEmpty());
    }

    void switchTo(String next) {
        if (!canContinue(next)) throw new IllegalArgumentException();
        receiver = next;
        scoped = true;
    }

    void complete(String question, String author, String answer) {
        pairs.add("我\n" + question + "\n" + author + "\n" + answer);
        if (pairs.size() > 12) pairs.remove(0);
    }
}
