# SurveyNinja

Build surveys, read responses and make reports in [SurveyNinja](https://surveyninja.io) from your agent. The plugin
adds two things: the SurveyNinja MCP server and 25 ready-made skills, from a survey brief to a report you can send.

## Before you start

You need a SurveyNinja account. [Sign up for free](https://app.surveyninja.io/#signup) if you don't have one: the
server works on every plan, Free included. The plugin needs no API key.

## Sign in

Open **Customizations** in the Antigravity App, find the SurveyNinja server and click **Authenticate** (or use the
sign-in card in chat). In the Antigravity CLI, open `/plugin`, expand surveyninja under **Installed** and choose
**Sign in**.

SurveyNinja opens in the browser: choose a workspace and click **Allow access**. If the browser shows an authorization
code instead of returning to Antigravity on its own, copy the code and paste it into Antigravity to finish connecting.

## What is inside

- **The MCP server** `https://mcp.surveyninja.io/mcp/v1` (Streamable HTTP, OAuth): more than 160 tools for surveys,
  logic, design, publishing, responses, reports, exports and sharing. Every tool is marked as read-only or as
  changing data, and the ones that delete or overwrite data are marked destructive, so the agent asks before it
  calls them.
- **The skills**: step-by-step instructions for jobs such as writing a survey from a brief, checking it before
  launch, reading open answers, comparing A/B variants or setting up notifications. Each skill has a "What not to
  do" section. Run one with `/<skill-name>`, for example `/surveyninja-survey-from-brief`, or just describe the job.

## Try

- "Build a customer satisfaction survey from this brief and show me the draft."
- "Check my latest survey before launch: logic, required questions and the thank-you screen."
- "How many responses came in this week, and what do people say in the open answers?"

The full list of skills and tools and the changelog are in the
[repository](https://github.com/surveyninjaio/surveyninja-mcp).

## Privacy

The plugin runs nothing on your computer: the skills are text instructions, and the plugin only adds the server
address to Antigravity. The one connection is to `https://mcp.surveyninja.io/mcp/v1` over HTTPS, and it carries what
your agent asks for: your surveys, responses and reports in your SurveyNinja account. SurveyNinja handles that data
under the [privacy policy](https://surveyninja.io/privacy).

## Support

Questions and help: team@surveyninja.io. License: MIT.
