TSB Roster Editor – User Guide

A lightweight desktop tool for editing Tecmo Super Bowl
(TSBTool-compatible) roster files without breaking ROM formatting.

------------------------------------------------------------------------

Overview

This tool allows you to: - Search players - Swap players safely - Move
players between teams - Perform multi-player trades - Execute balanced
trades (auto return players) - Delete players - Undo actions - Save a
new modified roster file

Your original file is never changed.

------------------------------------------------------------------------

Getting Started

1.  Run the app: python tsb_roster_editor.py

2.  Click “Load File” and select your roster file.

------------------------------------------------------------------------

Searching Players

-   Enter a name (e.g. brady)
-   Click Search

------------------------------------------------------------------------

Team Filter

-   Select a team from dropdown
-   Click Apply Team Filter

------------------------------------------------------------------------

Quick Swap

-   Click Player A
-   Click Player B

Players swap instantly (position-safe)

------------------------------------------------------------------------

Trade System

Format: player name -> team

Example: joe FLACCO -> patriots tom BRADY -> ravens

------------------------------------------------------------------------

Trade Modes

MOVE: - Moves player only

SWAP: - Swaps same-position player

BALANCED: - Adds player to team - Automatically sends back matching
position

------------------------------------------------------------------------

Delete Player

-   Select player
-   Click Delete Player

------------------------------------------------------------------------

Undo

-   Click Undo to revert last action

------------------------------------------------------------------------

Save File

-   Click Save New File
-   Original file remains unchanged

------------------------------------------------------------------------

Notes

-   Case-insensitive search
-   Team names must match file
-   Use full names for best results

------------------------------------------------------------------------

Example Workflows

Quick swap: flacco -> patriots (SWAP mode)

Balanced trade: calvin johnson -> ravens philip rivers -> ravens
(BALANCED mode)

------------------------------------------------------------------------

Enjoy editing your Tecmo rosters!
