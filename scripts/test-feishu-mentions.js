const assert = require("node:assert/strict");
const { normalizeFeishuTextEvent } = require("../src/presentation/message/normalizers");

const config = { defaultWorkspaceId: "default" };

function normalize(text, mentions) {
  return normalizeFeishuTextEvent({
    message: {
      message_type: "text",
      content: JSON.stringify({ text }),
      mentions,
    },
  }, config);
}

const keyedMention = normalize(
  "@_user_1， /codex bind /home/bot/projects/knowledge-workbench",
  [{ key: "@_user_1", name: "Codex" }]
);
assert.equal(keyedMention.text, "/codex bind /home/bot/projects/knowledge-workbench");
assert.equal(keyedMention.command, "bind");

const namedMention = normalize(
  "@Codex, 只回复 KW_GROUP_CODEX_OK",
  [{ key: "@_user_1", name: "Codex" }]
);
assert.equal(namedMention.text, "只回复 KW_GROUP_CODEX_OK");
assert.equal(namedMention.command, "message");

const directMessage = normalize("/codex where", []);
assert.equal(directMessage.text, "/codex where");
assert.equal(directMessage.command, "where");

console.log("Feishu mention normalization tests passed.");
