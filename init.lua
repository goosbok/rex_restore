rex.set("resume.trust.kimi", {
  command = { { "kimi-code", "kimi" }, { "-r", "--session" }, rex.match.uuid { prefix = "session_" } },
})
