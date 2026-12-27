-- The mail side of /feedback. Run: /usr/bin/osascript mail.applescript <verb> ...
--   find <app> [days]                   messages in any inbox whose subject or text names the app (default 14 days)
--   thread <subject bit>                every message of a thread, both sides, with its attachments listed
--   save <message id> <folder>          that message's attachments
--   reply <message id> <from> <file>    sends the text file as a reply, on the thread
property boxes : {"INBOX", "Jaybulb", "Dev", "Archive", "All Mail", "Sent Messages", "Sent Mail", "Personal"}

on run argv
	set verb to item 1 of argv
	if verb is "find" then
		set n to 14
		if (count of argv) > 2 then set n to (item 3 of argv) as integer
		return find(item 2 of argv, n)
	else if verb is "thread" then
		return thread(item 2 of argv)
	else if verb is "save" then
		return saveFiles((item 2 of argv) as integer, item 3 of argv)
	else if verb is "reply" then
		return replyTo((item 2 of argv) as integer, item 3 of argv, item 4 of argv)
	end if
end run

on find(app_, n)
	set r to ""
	set cutoff to (current date) - n * days
	tell application "Mail"
		repeat with a in accounts
			repeat with bn in {"INBOX", "Jaybulb"}
				try
					set b to mailbox bn of a
					set k to count of messages of b
					if k > 80 then set k to 80 -- newest first, and one request for the lot: asking message by message takes minutes
					set {idList, subList, fromList, whenList} to {id, subject, sender, date received} of messages 1 thru k of b
					repeat with i from 1 to k
						if item i of whenList > cutoff then
							set f to item i of fromList
							set hit to (item i of subList) contains app_
							if not hit and f does not contain "reply" and f does not contain "notif" then
								try
									set hit to (content of message i of b) contains app_
								end try
							end if
							if hit then set r to r & (item i of idList) & " | " & (item i of whenList as string) & " | " & f & " | " & (item i of subList) & linefeed
						end if
					end repeat
				end try
			end repeat
		end repeat
	end tell
	return r
end find

on thread(bit)
	set r to ""
	tell application "Mail"
		repeat with a in accounts
			repeat with bn in boxes
				try
					repeat with m in (messages of mailbox bn of a whose subject contains bit)
						set r to r & "=====" & linefeed & "ID " & (id of m) & " IN " & (name of a) & "/" & bn & linefeed & "DATE " & (date received of m as string) & linefeed & "FROM " & (sender of m) & linefeed & "SUBJECT " & (subject of m) & linefeed & "FILES "
						repeat with t in mail attachments of m
							set r to r & (name of t) & "; "
						end repeat
						set r to r & linefeed & (content of m) & linefeed
					end repeat
				end try
			end repeat
		end repeat
	end tell
	return r
end thread

on byId(i)
	tell application "Mail"
		repeat with a in accounts
			repeat with bn in boxes
				try
					return item 1 of (messages of mailbox bn of a whose id is i)
				end try
			end repeat
		end repeat
	end tell
	error "No message with id " & i
end byId

on saveFiles(i, d)
	set m to byId(i)
	set k to 0
	tell application "Mail"
		repeat with t in mail attachments of m
			set k to k + 1
			save t in POSIX file (d & "/" & k & "-" & (name of t))
		end repeat
	end tell
	return k
end saveFiles

on replyTo(i, from_, f)
	set body_ to read POSIX file f as «class utf8»
	set m to byId(i)
	tell application "Mail"
		set o to reply m opening window false
		set content of o to body_
		set sender of o to from_
		send o
	end tell
	return "sent"
end replyTo
