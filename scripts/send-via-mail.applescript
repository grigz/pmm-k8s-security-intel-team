#!/usr/bin/env osascript
-- Send digest via Mail.app (fallback when gws Gmail API is unavailable)
on run argv
  if (count of argv) < 3 then
    error "Usage: send-via-mail.applescript <to> <subject> <htmlFile> [attachment]"
  end if
  set recipientAddr to item 1 of argv
  set msgSubject to item 2 of argv
  set htmlFile to POSIX file (item 3 of argv)
  set htmlBody to read htmlFile as «class utf8»

  tell application "Mail"
    set newMsg to make new outgoing message with properties {subject:msgSubject, visible:false}
    tell newMsg
      set content to htmlBody
      make new to recipient at end of to recipients with properties {address:recipientAddr}
      if (count of argv) ≥ 4 then
        make new attachment with properties {file name:(POSIX file (item 4 of argv))} at after the last paragraph
      end if
      send
    end tell
  end tell
end run
