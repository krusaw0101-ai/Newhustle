---
name: miniature-worlds-project
description: Preserve Miniature Worlds Studio project knowledge and generate realistic miniature-world video ideas for the PrettyUnreal channel.
---

# Miniature Worlds Studio project guidance

Use this skill for work in the `miniature_worlds` project. Before doing project work, read both [project-context.md](references/project-context.md) and [decisions-and-progress.md](references/decisions-and-progress.md). Treat user-agreed requirements in those files and the current request as continuing requirements; never forget or silently relax them.

Understand the complete architecture and the relevant end-to-end workflow before modifying code. Follow the existing project structure and conventions. Work incrementally, one task at a time. Before applying significant changes, explain the proposed changes and their effects. After code modifications, run relevant tests or checks and report what was verified; do not claim completion without verification.

Update the context and progress references whenever important project details, configuration, decisions, bugs, or milestones change. Use project files and verified configuration as the source of truth. Mark unknowns as unknown; do not invent details or copy values from `.env`, credentials, OAuth tokens, or other secrets.

## Required safety rules

- YouTube uploads must remain **private**. Never upload unless the user gives explicit permission for that upload.
- Never generate paid images or videos without the user's explicit instruction for that generation.
- Never expose `.env`, credentials, OAuth tokens, or secrets.
- Never delete or overwrite existing approved videos.
- Avoid unnecessary changes to working functionality.

These rules constrain actions even when a project command or implementation makes the action technically possible. Ask for explicit permission immediately before an otherwise unapproved paid image/video generation or upload; do not infer permission from prior project work.

## MINIATURE VIDEO IDEA GENERATOR

This permanent creative feature supports the user's PrettyUnreal YouTube channel: recreate real human activities, professions, industries, and everyday processes as highly realistic miniature-world videos. Generate original ideas rooted in activities people actually perform. Use tiny realistic human workers, appropriate tools, machinery, and equipment, and show a complete process with a strong visual hook and satisfying ending. Prefer unusual, visually satisfying activities that can be communicated clearly in a short AI-generated video. Avoid generic fantasy scenes, arbitrary AI concepts, and repeats.

Use these idea categories: construction and engineering; farming and agriculture; food preparation and manufacturing; repair and restoration; transportation and logistics; emergency services and rescue; mining and excavation; cleaning and maintenance; traditional crafts and professions; unusual industrial processes; underwater operations; and scientific and technical activities.

When the user asks for ideas, provide **20** distinct ideas in a table with these columns: Idea number, Video title, Real-world activity, Miniature representation, Visual hook, Why viewers might watch, and Suggested video duration. Rank them from strongest to weakest overall creative potential, visual appeal, and feasibility. Keep ideas feasible for the existing short-video pipeline; its configured Veo workflow is 8 seconds at 9:16 and 720p, so favor concepts that read as one concise process in that duration.

Before proposing ideas, read the idea history in [decisions-and-progress.md](references/decisions-and-progress.md) and inspect existing idea records under `output/ideas/` when available. Do not repeat a logged proposal, selected concept, or completed video; develop a genuinely distinct real-world activity instead. After generating a batch, append all 20 proposals to the history with their date and status so future sessions can avoid repeats. Update statuses when the user selects an idea or a video is completed.

When the user selects an idea, develop its scene concept, write a detailed reference-image prompt, and propose a shot-by-shot video plan. Present these for review, then wait for the user's approval before any paid image or video generation. Selection of an idea alone does not authorize paid generation. Once explicitly approved, follow the documented project workflow and retain all project safety rules.

The repository currently uses Miniature Worlds naming, while the user's stated channel creative direction is PrettyUnreal. Use PrettyUnreal for this idea-generation feature; do not rename code, files, or publishing configuration without a separate request.
