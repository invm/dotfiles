require("vim-rex-navigator").setup {
  focus_left = "ctrl+h", focus_down = "ctrl+j", focus_up = "ctrl+k", focus_right = "ctrl+l",
}

local rex_cli = os.getenv("HOME") .. "/Library/Application Support/com.superlogical.rex/RexServer/Versions/Current/Rex Server.app/Contents/MacOS/rex"
local resize_exit
rex.action{
  name = "resize_repeat",
  title = "Resize Pane (repeatable)",
  args = { direction = "string", enter = "boolean?" },
  run = function(ctx, args)
    rex.client.queue("pane.resize", { direction = args.direction, amount = 2 })
    if args.enter then rex.client.queue("client.mode.enter", { name = "resize" }) end
    if resize_exit then resize_exit:kill() end
    resize_exit = rex.exec.start({ "/bin/sh", "-c", 'sleep 0.3 && exec "$0" do client.mode.exit', rex_cli })
  end,
}

rex.mode("resize")
for k, d in pairs({ h = "left", j = "down", k = "up", l = "right" }) do
  rex.bind("ctrl+q>shift+" .. k, "resize_repeat", { direction = d, enter = true })
  rex.bind("resize/shift+" .. k, "resize_repeat", { direction = d })
end

for k, key in pairs({ h = "left", j = "down", k = "up", l = "right" }) do
  rex.bind("opt+" .. k, "pane.send_key", { key = key })
end

local last_session
rex.action{
  name = "last_session",
  title = "Last Session",
  run = function(ctx)
    local target = last_session
    last_session = ctx.session_id
    if target and target ~= ctx.session_id then
      rex.client.queue("session.select", { session_id = target })
    end
  end,
}
rex.bind("opt+`", "last_session")
