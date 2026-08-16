const assert = require("node:assert/strict");
const messageUtils = require("../src/infra/codex/message-utils");
const {
  handleApprovalCardActionAsync,
  sendApprovalPrompt,
} = require("../src/domain/approval/approval-service");

const threadId = "thread-parallel-test";
const byThread = new Map();
const byRequest = new Map();
const approvalMessage = (id, command) => ({
  id,
  method: "item/commandExecution/requestApproval",
  params: { threadId, command },
});

messageUtils.trackPendingApproval(byThread, byRequest, approvalMessage(12, ["ls", "-la"]));
messageUtils.trackPendingApproval(byThread, byRequest, approvalMessage(13, ["find", "."]));
messageUtils.trackPendingApproval(byThread, byRequest, approvalMessage(14, ["node", "audit.mjs"]));

assert.equal(byThread.get(threadId).requestId, 14, "slash command should target latest request");
assert.deepEqual([...byRequest.keys()], [
  `${threadId}:12`,
  `${threadId}:13`,
  `${threadId}:14`,
]);

const responses = [];
const cards = [];
const runtime = {
  pendingApprovalByThreadId: byThread,
  pendingApprovalByRequestKey: byRequest,
  pendingChatContextByThreadId: new Map([[threadId, {
    chatId: "chat-1",
    messageId: "message-1",
    threadKey: "thread-key-1",
  }]]),
  bindingKeyByThreadId: new Map(),
  pendingChatContextByBindingKey: new Map(),
  inFlightApprovalRequestKeys: new Set(),
  codex: {
    async sendResponse(id, payload) { responses.push({ id, payload }); },
  },
  resolveWorkspaceRootForThread() { return "/tmp/workspace"; },
  setPendingThreadContext() {},
  async sendInteractiveApprovalCard({ approval }) {
    cards.push(approval.requestId);
    return { data: { message_id: `card-${approval.requestId}` } };
  },
  async sendCardActionFeedback() {},
  async updateInteractiveCard() {},
};

async function main() {
  for (const requestId of [12, 13, 14]) {
    await sendApprovalPrompt(runtime, { threadId, requestId, reason: "test" });
  }
  assert.deepEqual(cards, [12, 13, 14], "each card must embed its own request");

  for (const requestId of [12, 13, 14]) {
    await handleApprovalCardActionAsync(runtime, {
      kind: "approval",
      decision: "approve",
      scope: "once",
      requestId,
      threadId,
    }, {});
  }

  assert.deepEqual(responses.map((entry) => entry.id), [12, 13, 14]);
  assert.equal(byRequest.size, 0);
  assert.equal(byThread.has(threadId), false);
  console.log("parallel approval tests passed.");
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
