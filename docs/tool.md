# Tool Cog Documentation
Utility tools and helper commands.
Command group name: `tool`

## Formats
The encode and decode commands share the same list of formats.

| Format | Encoded looks like | Notes |
|------|------|------|
| Base64 | `SGk=` | Decoding requires valid Base64, including padding. |
| Binary | `01001000 01101001` | One 8 bit group per byte, separated by spaces. |
| Hex | `48 69` | One pair of hex digits per byte. Decoding accepts the pairs with or without spaces. |
| URL | `Hi%20there` | Percent encoding, as used in links. Every character that isn't a letter, digit, or one of `_.-~` is encoded. |
| Base32 | `JBUQ====` | Decoding ignores case and spaces, and adds missing padding. |
| Morse | `.... ..` | Letters are separated by spaces and words by ` / `. Supports letters, digits, and common punctuation. Decoded text is uppercase. |
| Unicode | `U+0048 U+0069` | One code point per character. Decoding also accepts plain hex like `48 69`, separated by spaces or commas. |

Text is converted to and from UTF-8 for every format except Morse and Unicode, which work on characters directly.

## /tool encode
Encode text into another format.

**Parameters**

| Name | Type | Required | Description |
|------|------|----------|--------------|
| format | choice | yes | The format to encode into. |
| text | string | yes | The text to encode. |

**Behavior**
The command defers its response, then encodes the text into the chosen format.
For Morse, if the text has characters with no Morse code, for example accented letters or emoji, the command replies with an error message naming them, such as `É and 😀 can't be written in Morse.`
If encoding passes, the command replies with the encoded text.

**Example**
Input: `/tool encode format: Hex text: Hi`
Output: `**48 69** was the Hex encoded result.`

## /tool decode
Decode text from another format.

**Parameters**

| Name | Type | Required | Description |
|------|------|----------|--------------|
| format | choice | yes | The format to decode from. |
| text | string | yes | The text to decode. |

**Behavior**
The command defers its response, then decodes the text from the chosen format.
If the text isn't valid for that format, the command replies with an error message, such as `That doesn't look like Hex.`
If the text decodes but the result isn't valid UTF-8 text, the command replies with `That decodes to something that isn't text.`
If decoding passes, the command replies with the decoded text.

**Example**
Input: `/tool decode format: Morse text: .... ..`
Output: `**HI** was the Morse decoded result.`

**Error handling**
If the result is longer than 3900 characters, the command replies with `That result is too long to send.`, since it wouldn't fit in a Discord message. Encoding can make text several times longer, especially Binary and Unicode.
If the result is empty, for example when decoding only spaces, the command replies with `There's nothing to show.`
Mentions in the result are suppressed, so decoded text will not ping users, roles, or everyone.

## /tool speak
Speak through Melvin. Sends a message as the bot, with an optional attachment.

**Parameters**

| Name | Type | Required | Description |
|------|------|----------|--------------|
| text | string | yes | The message text to send. |
| attachment | attachment | no | Optional attachment to include with the message. |
| containerized | boolean | no | Send the message in a container. Defaults to true. |

**Permissions**
Requires the Manage Messages permission. If the user does not have this permission, the command shows a gated response instead of running **unless the user is using the speak command in a private message, or group chat.**

**Behavior**

If containerized is true, the text is sent inside a container. If an attachment is provided, it is converted to a file and shown in a gallery item in the container, below the text.
If containerized is false, the text is sent as a plain message with no container. If an attachment is provided, it is included as a regular file attachment.
In both cases, mentions in the text are suppressed, so the message will not ping users, roles, or everyone.

**Error handling**
If the command is run by a user without the Manage Messages permission **inside a server**, a gated response is shown instead. This response is ephemeral, meaning only the user who ran the command can see it.

## /tool urban
Look up a word on Urban Dictionary.

**Parameters**

| Name | Type | Required | Description |
|------|------|----------|--------------|
| word | string | yes | The word or phrase to look up. |

**Behavior**
The command defers its response and looks the word up through the Urban Dictionary API.
The reply is a paginated layout with one definition per page, in the order Urban Dictionary returns them, up to ten. The title shows the word, with a link button to its Urban Dictionary page.
Each page shows the definition, the example if there is one, and a footer with the vote counts, the author, the date it was written, and a permalink. Words Urban Dictionary marks as links in the text become links to their own definitions.
Long definitions are cut to 1200 characters and long examples to 600, ending with "...".
The page buttons stop responding after five minutes and are disabled.
Mentions in the reply are suppressed.

**Example**
Input: `/tool urban word: chud`
Output: A layout titled "chud" showing the first definition, with buttons to page through the rest.

**Error handling**
If no definitions are found, the command replies with an ephemeral error message.
If Urban Dictionary cannot be reached or does not respond within ten seconds, the command replies with an ephemeral error message.

## /tool wiki
Look up a Wikipedia article, or get a random one.

**Parameters**

| Name | Type | Required | Description |
|------|------|----------|--------------|
| query | string | no | The article to look up. Leave it empty for a random article. |

**Behavior**
While typing the query, Melvin suggests up to 25 matching article titles from Wikipedia. Picking a suggestion is the easiest way to land on the right article, but any text can be sent.
The command defers its response and looks the article up on English Wikipedia. Redirects are followed, so a query like `nyc` shows the article for New York City.
The reply shows the article's title, its short description, the opening summary, and the lead image if it has one. A link button next to the title opens the full article. Summaries longer than 1500 characters are cut, ending with "...".
If the query is left empty, the command shows a random article instead, with an `Another` button underneath that swaps it for a new random article. Anyone who can see the reply can press it. The button stops responding after five minutes and is disabled.
Mentions in the reply are suppressed.

**Example**
Input: `/tool wiki query: Octopus`
Output: A layout titled "Octopus" with its summary, the lead image, and a button to open the article.

**Error handling**
If no article matches the query, the command replies with an ephemeral error message.
If the query matches a disambiguation page, such as `Python`, the command replies with an ephemeral error message asking for something more specific.
If Wikipedia cannot be reached or does not respond within ten seconds, the command replies with an ephemeral error message.

## /tool 8ball
Ask the magic 8ball a question. Mentions in the prompt are shown but never pinged.

**Parameters**

| Name | Type | Required | Description |
|------|------|----------|--------------|
| prompt | string | yes | The question for the 8ball. |

**Behavior**
The command replies with the question and one of nine answers, picked at random. `@everyone` and `@here` in the question don't ping anyone.

**Example**
Input: `/tool 8ball prompt: Will it rain tomorrow?`
Output: `**Will it rain tomorrow?**`, followed by an answer like `Without a doubt.`

## /tool remind
Set a reminder. Melvin posts it in the channel where the command was used, and mentions you.

**Parameters**
`duration` (required): how long from now, like `10m`, `2h`, or `3d`. Accepts seconds (`s`), minutes (`m`), hours (`h`), and days (`d`).
`message` (required): what to remind you about, up to 300 characters.

**Permissions**
None.

**Behavior**
Durations must be between 1 minute and 365 days. Each user can have up to 25 reminders at once. The reply is only visible to you and shows the reminder number and when it's due.
Reminders are checked every 15 seconds, so a reminder can be up to 15 seconds late. They're saved, so they still fire after a restart.
If the tool module is turned off in a server, its reminders wait until it's turned back on.
If the channel has been deleted, or Melvin can no longer post there, the reminder is dropped.

**Example**
Input: `/tool remind duration:2h message:check the oven`
Output: `Reminder #4 set`, due in 2 hours.

## /tool reminders
List your reminders, soonest first. The reply is only visible to you. Each entry shows its number, when it's due, and the start of its message.

## /tool forget
Cancel one of your reminders.

**Parameters**
`reminder_id` (required): the number shown by `/tool reminders` or when the reminder was set.

**Behavior**
You can only cancel your own reminders.
