-- vendored from pankrashin/vim-rex-navigator@4431527 (rex/vim-rex-navigator.lua), trimmed to focus only
local M = {}

local VIM = { vim = true, nvim = true }

local function is_vim(block_id)
  local p = rex.block.call('com.superlogical.terminal', 'process', { block_id = block_id })
  return p ~= nil and p.foreground ~= nil and VIM[p.foreground.name] == true
end

local function active_window()
  local view = rex.session.view({})

  for _, window in ipairs(view.windows) do
    if window.window_id == view.active_window_id then return window end
  end
end

local function focus(ctx, dir)
  if is_vim(ctx.block_id) then return false end

  local window = active_window()
  if window == nil or window.zoomed_block_id then return end

  rex.session.focus_direction({ direction = dir, wrap = false })
  return true
end

function M.setup(opts)
  for _, dir in ipairs({ 'left', 'down', 'up', 'right' }) do
    rex.unbind('opt+cmd+' .. dir, 'pane.focus.' .. dir)
    rex.bind(opts['focus_' .. dir], function(ctx) return focus(ctx, dir) end)
  end

  -- this action is called from (n)vim
  rex.action({
    name = 'vim_rex_focus',
    title = 'Focus Neighbouring Rex Pane',
    args = { direction = 'string' },
    run = function(ctx, args) rex.session.focus_direction({ direction = args.direction, wrap = false }) end,
  })
end

return M
