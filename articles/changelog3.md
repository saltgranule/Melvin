---
title: Changelog 04/12/26
author: saltgranule
date: 2026-12-04 02:00
summary: Changelog for Melvin as of 04/12/2026
thumbnail: media/thumbnail/brand-shift.jpg
contributors: DinoCDX, Fantastic-Fanta, ImKajii, Saltgranule
---

## reaction roles and the rebrand
### reaction roles

Melvin can now hand out roles through buttons and dropdowns, thanks to Dino.

- new reaction roles module, run /reactionroles new to start a panel, it opens an editor with a live preview so you can see what your members will see
- panels can have up to 4 rows, each one is either buttons, a multi-select dropdown or a single-select dropdown
- nothing changes until you hit apply, and publish asks for a channel and posts it there
- to edit a live panel, right-click the message and choose Edit reaction panel (long-press on mobile), or use /reactionroles edit
- every option can toggle a role, only add it or only remove it
  - you can also group options so members only get one of them, or require another role before they can pick it
- panels keep working after Melvin restarts, and their role changes show up in your audit logs
- the module has quite a lot to it, so read the [reaction roles docs](/docs/reactionroles) for the full list of limits and checks

### mentions

- Melvin no longer pings anyone by default, so text passed through a command can't be used to ping everyone, a role or a member, thanks to Fanta for this
  - anything that's meant to ping still does, like {member} in your welcome messages

### tool

- the vote counts on urban dictionary definitions work again, the old source for them was broken, also Fanta

### config

- long setting descriptions no longer get cut off when you edit a setting in discord, thanks to Kajii for this

### style

- the default colour is now Melvin's new orange (DC7A52), replacing the old one (F4A261)

## the redesign

The whole site has been redesigned again, and is now styled after Windows 10, i'm a big fan of it, and i do have to credit Microsoft's design team. The fonts and icons are now Segoe UI and Segoe MDL2.

## smaller changes

- search is now the same everywhere, press / or Ctrl+K to open it
- the navbar and footer are now styled after Microsoft's, and the navbar finally has a proper menu on phones
- link previews have new images to match the redesign
- /melvin now has new art
- the support server now posts when Melvin joins or leaves a server, names are censored and the server ID isn't shown

on a bigger note, upon uploading this i fat fingered the delete button on the /data dir on my hosting panel, deleting any data melvin held, sorry about that, please restore it!!
