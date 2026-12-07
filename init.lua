rex.set("resume.trust.kimi", {
  command = { "kimi-code", "--session", rex.match.uuid { prefix = "session_" } },
})
