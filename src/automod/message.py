import re
import discord
from src.config import get_blocked_words


#patterns used to detect links and invites
URL_PATTERN = re.compile(r"(?:https?://|www\.)\S+|\b(?:[a-z0-9-]+\.)+[a-z]{2,}(?:/\S*)?", re.IGNORECASE)

INVITE_PATTERN = re.compile(r"(?:https?://)?(?:www\.)?(?:discord\.gg|discord(?:app)?\.com/invite)/[A-Za-z0-9-]+", re.IGNORECASE)

#discord custom emoji format
EMOJI_PATTERN = re.compile(r"<a?:\w+:\d+>")


class MessageDetector:

    #check a message against enabled AutoMod filters
    def detect(self, message: discord.Message, filters: dict):

        violations = []

        #ignore DMs and messages sent by bots
        if message.guild is None or message.author.bot:
            return violations

        content = message.content
        guild_id = message.guild.id

        #LINKS
        config = filters.get("links")
        if config:
            links = [link for link in URL_PATTERN.findall(content) if not INVITE_PATTERN.search(link)]

            if len(links) >= config["threshold"]:
                violations.append({"filter": "links", "reason": "Sending links is not allowed."})

        #DISCORD INVITES
        config = filters.get("invites")
        if config:
            invites = INVITE_PATTERN.findall(content)

            if len(invites) >= config["threshold"]:
                violations.append({"filter": "invites", "reason": "Sending Discord invites is not allowed."})

        #MENTIONS
        config = filters.get("mentions")
        if config:
            mention_count = (len(message.mentions) + len(message.role_mentions) + int(message.mention_everyone))

            if mention_count >= config["threshold"]:
                violations.append({"filter": "mentions", "reason": "Too many mentions in one message."})

        #CAPITAL LETTERS
        config = filters.get("caps")
        if config:
            letters = [char for char in content if char.isalpha()]

            if len(letters) >= 10:
                uppercase = sum(1 for char in letters if char.isupper())
                percentage = (uppercase / len(letters)) * 100

                if percentage >= config["threshold"]:
                    violations.append({"filter": "caps", "reason": "Too many capital letters."})

        #CHARACTER LIMIT
        config = filters.get("characters")
        if config:
            if len(content) > config["threshold"]:
                violations.append({"filter": "characters", "reason": "Message exceeds the character limit."})

        #ATTACHMENTS
        config = filters.get("attachments")
        if config:
            if len(message.attachments) >= config["threshold"]:
                violations.append({"filter": "attachments", "reason": "Too many attachments in one message."})

        #CUSTOM EMOJIS
        config = filters.get("emojis")
        if config:
            emojis = EMOJI_PATTERN.findall(content)

            if len(emojis) >= config["threshold"]:
                violations.append({"filter": "emojis", "reason": "Too many custom emojis in one message."})

        #EMBEDS
        config = filters.get("embeds")
        if config:
            if len(message.embeds) >= config["threshold"]:
                violations.append({"filter": "embeds", "reason": "Embeds are not allowed."})

        #BLOCKED WORDS
        config = filters.get("blocked_words")
        if config:
            blocked_words = get_blocked_words(guild_id)

            for word_id, word, match_type in blocked_words:
                if match_type == "exact":
                    matched = content.casefold().strip() == word.casefold()
                else:
                    matched = word.casefold() in content.casefold()

                if matched:
                    violations.append({"filter": "blocked_words", "reason": f"Message contains a blocked word."})
                    break

        return violations
