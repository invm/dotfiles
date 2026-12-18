#!/bin/bash
# In auto mode a rewritten command gets itself or its batch refused: https://github.com/rtk-ai/rtk/issues/4627
input=$(cat)
[ "$(jq -r .permission_mode <<<"$input")" = auto ] || rtk hook claude <<<"$input"
