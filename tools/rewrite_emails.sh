#!/bin/sh
export FILTER_BRANCH_SQUELCH_WARNING=1
git filter-branch -f --env-filter '
case "$GIT_AUTHOR_EMAIL" in
  chh337@users.noreply.github.com)
    export GIT_AUTHOR_EMAIL="354281028+chh337@users.noreply.github.com"
    ;;
  xzc100@users.noreply.github.com)
    export GIT_AUTHOR_EMAIL="368570835+xzc100@users.noreply.github.com"
    ;;
esac
export GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
' -- --all
