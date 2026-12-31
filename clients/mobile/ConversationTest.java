package local.scitaste.openpreview;

/** Pure JVM check for the Android conversation state. Run with -ea. */
public final class ConversationTest {
    public static void main(String[] args) {
        Conversation c = new Conversation("codex", false);
        assert !c.canContinue("qwen");
        c.complete("first", "Codex", "one");
        assert !c.canContinue("demo") && !c.canContinue("acp");
        c.switchTo("qwen");
        assert c.scoped && c.pairs.size() == 1 && c.receiver.equals("qwen");
        c.complete("second", "Qwen Code", "two");
        c.switchTo("codex");
        assert c.scoped && c.pairs.get(1).contains("Qwen Code");
        for (int i = 0; i < 12; i++) c.complete("q" + i, "Codex", "a");
        assert c.pairs.size() == 12 && !c.pairs.get(0).contains("first");
        assert new Conversation("qwen", false).pairs.isEmpty();
    }
}
