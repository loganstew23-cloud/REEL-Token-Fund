# shorts-video skill

## Install for all projects (on your computer)
```
curl -fsSL https://claude.ai/install.sh | bash        # Claude Code native installer (once)
git clone -b claude/quirky-wozniak-5q8o85 https://github.com/loganstew23-cloud/REEL-Token-Fund /tmp/reel
mkdir -p ~/.claude/skills && cp -r /tmp/reel/.claude/skills/shorts-video ~/.claude/skills/
cd ~/.claude/skills/shorts-video && npm i && npm i playwright && npx playwright install chromium
```
Needs Node 18+ and ffmpeg. Then in any project: "make a short about X in Lego style".



## Optional MCP servers (user scope = all projects)
```
claude mcp add --transport http --scope user threejsresources https://threejsresources.com/api/mcp
claude mcp add --scope user playwright -- npx @playwright/mcp@latest
claude mcp add --scope user blender -- uvx blender-mcp
```
