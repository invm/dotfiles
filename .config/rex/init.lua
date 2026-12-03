require("vim-rex-navigator").setup {
  focus_left = "ctrl+h", focus_down = "ctrl+j", focus_up = "ctrl+k", focus_right = "ctrl+l",
  move = false, resize = false, close = false,
}

local terminal = "com.superlogical.terminal"
local alt_screen = { [47] = true, [1047] = true, [1049] = true }

local function full_screen(block_id)
  local r = rex.block.call(terminal, "modes", { block_id = block_id })
  for _, m in ipairs(r and r.modes or {}) do
    if alt_screen[m.number] and m.set then return true end
  end
  return false
end

rex.action{
  name = "scroll_step",
  title = "Scroll Step",
  args = { direction = "string" },
  run = function(ctx, args)
    local up = args.direction == "up"
    if ctx.block_id and full_screen(ctx.block_id) then
      rex.block.call(terminal, "write", {
        block_id = ctx.block_id,
        data = up and "\27[5~" or "\27[6~",
      })
    else
      rex.client.queue(up and "client.prompt.previous" or "client.prompt.next")
    end
  end,
}

rex.mode("scroll", { exclusive = true })
rex.bind("ctrl+q>u", "client.mode.enter", { name = "scroll" })
for _, k in ipairs({ "k", "up" }) do rex.bind("scroll/" .. k, "scroll_step", { direction = "up" }) end
for _, k in ipairs({ "j", "down" }) do rex.bind("scroll/" .. k, "scroll_step", { direction = "down" }) end
rex.bind("scroll/q", "client.mode.exit")

local rex_cli = os.getenv("HOME") .. "/Library/Application Support/com.superlogical.rex/RexServer/Versions/Current/Rex Server.app/Contents/MacOS/rex"
local resize_exit
rex.action{
  name = "resize_repeat",
  title = "Resize Pane (repeatable)",
  args = { direction = "string", enter = "boolean?" },
  run = function(ctx, args)
    rex.invoke("vim_rex_resize", { direction = args.direction, amount = 2 })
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
