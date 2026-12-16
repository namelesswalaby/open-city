# Downtime privacy policy

Downtime is the Open City Discord help bot operated by walaby. Mention Downtime in `#ask-the-bot` to get a reply from a fixed set of game answers. Other people who can see the channel can also see your question and the bot’s reply. Please leave out personal details and secrets.

## What the bot receives

Discord sends server, channel and permission information and message events to the bot. These events can include a message ID, author information, a Discord user ID and mentions. When you mention Downtime, the app checks the message text for a supported question. It uses the server and channel IDs and permission information to decide whether it may reply. It does not use direct messages, open links or download attachments to answer questions.

## What the bot keeps

Downtime keeps the configured server and channel IDs while it serves the community. It uses a Discord user ID and a timestamp in memory to limit replies to one per user every 30 seconds. Expired entries are cleared when the next qualifying mention is processed, or when the bot stops. The bot does not write a message history to disk.

## Where the data goes

The bot matches questions locally and sends the selected answer to Discord. It does not send questions to a separate AI service, an advertising service or an analytics provider. Discord handles the messages on its platform under [Discord’s privacy policy](https://discord.com/privacy).

## Questions and deletion requests

Contact walaby privately through the Open City Discord server to ask about your data or request deletion of data the bot holds. A link to the relevant message can help identify it. Never send a password or token. You can delete your own messages in Discord. For help removing a bot reply, contact walaby.
