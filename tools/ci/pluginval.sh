#!/usr/bin/env bash
exec xvfb-run -a "$PLUGINVAL_BIN" "$@"
