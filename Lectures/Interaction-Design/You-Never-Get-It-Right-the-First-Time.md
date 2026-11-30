# You Never Get It Right the First Time

You never *make* something. You grow it. The first version is a guess, and its job is to be tried, so you find out what is wrong with it. Then the second version, and the third. At some point the pieces fall into place and the design feels obvious, so obvious that it is hard to believe it took four tries.

That last feeling hides the process. When you look at a finished app, you see the version that survived, not the ones before it. So it is easy to believe that good designers get it right at once, and that needing several tries means you are bad at it. It doesn't. It is the job.

Here is one small example, from a single afternoon of work on Zeeguu, the language learning app I build.

## The problem

Learners want to read a message a friend sent them in the language they are learning, in WhatsApp for example, with Zeeguu's help. The plan was that they share the message to Zeeguu. But on Android, WhatsApp has no Share button for a text message, only Copy and Forward. So the message has no way in.

## Version 0: the idea that died on paper

*Detect the clipboard.* When Zeeguu opens, check whether the clipboard holds a text in the language you learn, and offer to import it. No buttons at all.

It died before any code was written. Both iOS and Android show a warning when an app reads the clipboard on its own ("Zeeguu pasted from WhatsApp"), and it would also pick up whatever else you copied, such as passwords and addresses. It is magic that feels like snooping.

## Version 1: a Paste button in the Inbox

The Inbox is where shared texts already show up, so a "Paste a text" button went there. Two surprises:

- The same button had been built, and removed, ten days earlier. It was too big and too prominent. Nobody remembered why it went until we read the commit history.
- The new, discreet version was *badly aligned*, and it took **three taps** to work: the app's web view refused to read the clipboard, so a text box opened, and you pasted into that by hand.

## Version 2: fix what hurt

The button became the first row of the list, aligned with the rows below it. A native clipboard plugin made it one tap. The fallback box got padding, a Cancel button, and room for eight lines.

Better. Still wrong, and not because of anything in the list above.

## Version 3: move it where the need is

*"Paste should really be in Translate."* When you hold a foreign text, you go to Translate, not to an inbox. So the paste button moved there, next to the input field. A short paste gets translated. A long one, which no translation box handles well, opened automatically in the interactive reader, where you can tap word by word. And since you can now paste anything, the reader warns you when the text is not in the language you learn.

## Version 4: let the user decide

After trying it: *the automatic switch felt wrong.* You paste, and you are suddenly somewhere else.

So instead, the button tells you what it will do. When the text gets too long to translate, typed or pasted, the **Translate** button turns into **Translate interactively**. You decide. The input grows with the text instead of being one line. A long translation that used to come back empty without a word (results over 100 characters were filtered out) now has somewhere to go.

That one made sense right away. One field, one button, and the button says what happens next.

## Version 5: what the phone found

Ten minutes later, on the phone: the clipboard held a line copied from the terminal, a folder path and a timestamp. A short paste is translated at once, so the app dutifully translated `~/repos/teaching/tid-lecture-notes main* 18:05:19` into Bulgarian and saved it in the history.

The clipboard holds whatever you copied last, not what you meant. So a paste is now translated at once only when it looks like words; anything else waits in the field for you to decide. And the field got a × to clear it. That one was not on any list. It only became obvious once the field could hold something you didn't want.

## What to take from it

- **Each version answered a question that thinking alone could not.** Would three taps be acceptable? Does the Inbox feel like the place? Is the automatic switch helpful? You learn these by trying it, not by arguing about it.
- **The wrong versions were not waste.** The language warning, the native clipboard, and the growing input all came from versions that were later abandoned, and they all survived.
- **The final design is simpler than the first.** Iterating usually removes things.
- **Use it yourself, early, and on the real device.** Every turn here came from using the thing, not from looking at it. Version 5 only showed up on a phone, with a real clipboard.
- **Prefer telling to doing.** A button that says what it will do beats magic that does it for you. That is the difference between version 3 and version 4.
- **Read the history.** Version 1 repeated a mistake from ten days earlier. Commit messages that say *why* are how a team remembers.

Building each version was cheap, because the coding was done with an AI agent. That made it *easier* to throw versions away, not less necessary to try them. The judgment of what felt wrong stayed human, and it came from using each version.
