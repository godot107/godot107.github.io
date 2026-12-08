---
layout: page
permalink: /privacy/
title: privacy
description: What this site and its chat assistant keep about you, for how long, and how to have it deleted.
nav: false
---

_Last updated December 8, 2026._

I built this site to share my work, not to collect data about you. This page explains, in plain language,
what the site collects and why. If anything here is unclear, email me at
[contact@willieman.com](mailto:contact@willieman.com).

### Reading the site

- **Google Analytics, only if you say yes.** When you first visit, a banner asks whether you accept analytics cookies.
  Google Analytics doesn't load at all unless you click "Accept all". If you accept, it shows me how many people visit,
  which pages they read, how they found the site and roughly where they are (city or country level). It sets cookies to
  tell a returning visitor from a new one, and Google processes this data under
  [its own privacy policy](https://policies.google.com/privacy). Google Analytics doesn't store IP addresses, I only look
  at totals in Google's reports, and it never sees what you type into the chat.
  <button type="button" class="btn btn-sm btn-outline-primary" data-cc="show-preferencesModal">Change my cookie choice</button>
- **I don't sell visitor data**, and I don't share it with anyone beyond the services named on this page.
- **Hosting.** The site is hosted on GitHub Pages. Like any web host, GitHub may keep standard server logs
  (such as IP addresses) under [its own privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).
  I never see those logs.
- **Fonts and code libraries.** Pages load fonts and standard code libraries from public services (Google Fonts and
  jsDelivr), and a few pages show images hosted elsewhere (such as Medium). Like any server, they see your IP address
  when your browser fetches those files, and an image host may set its own cookie.
- **Comments.** Some posts have a comment section powered by giscus, which loads from giscus.app and stores comments
  as GitHub Discussions. You only share your GitHub account if you choose to sign in and comment.

### The chat assistant

The chat box in the corner is an AI assistant that answers questions from my posts and resume.
Here's exactly what happens to what you type:

- **Chats are deleted after 7 days.** I keep them for a week so I can spot wrong or unhelpful answers and fix them.
  After that they are deleted automatically.
- **Chats aren't tied to who you are.** Each conversation gets a random ID that lives only in your browser tab.
  The chat itself sets no cookies, needs no account and attaches no name.
- **Your IP address is never stored.** To stop abuse, the assistant limits how many questions one connection can ask
  per hour. It does this with a scrambled, one-way code of your IP address that can't be turned back into the address,
  and even that code is thrown away after about two hours.
- **Personal details are scrubbed.** If you type an email address, phone number or card number, it's replaced with
  "[removed]" before the question is answered or saved.
- **The AI doesn't keep your words.** Answers come from Anthropic's Claude model running on Amazon Bedrock.
  Under Amazon's terms, your question isn't stored by the model provider or used to train any model.
- **Deleted means deleted.** The chat database has no backups and no point-in-time restore turned on,
  so once a chat is deleted there's no copy anyone (including me) can bring back.
- **Server logs keep no chat text.** The system's own logs record only that a question happened, with a short random code,
  and are deleted after 14 days.

Even so, please don't type anything into the chat that you wouldn't want a stranger to read.

### Contacting me through the chat

- **The "Contact Willie" form only sends what you give it**, and only after you tick the consent box:
  your name, email and any company, role or message you add, plus the last three questions you asked in that chat,
  so I have context. It's emailed to me and kept for 180 days, then deleted. I only use it to reply to you.
- **Bot check.** The form and the job-fit check use Cloudflare Turnstile to block bots.
  Cloudflare sees your browser's challenge response under
  [its own privacy policy](https://www.cloudflare.com/privacypolicy/); I don't send it your IP address.
- **Questions the assistant couldn't answer** are kept for 90 days, without the rest of the chat,
  so I can add what's missing to the site.
- **Delete a chat yourself, right away.** The chat box has a "Delete chat" button. It deletes that conversation
  from the server immediately (including any question it saved as unanswered), then asks the server again and shows
  you the result, so you can see that nothing is left. Only your open browser tab knows the conversation's random ID,
  so nobody else can delete your chat, and the button works even when the assistant is switched off.
  It can't recall a Contact form you already sent; email me for that.

### Your choices

- **Delete it now.** Click "Delete chat" in the chat box (see above).
- **Or ask me.** Email [contact@willieman.com](mailto:contact@willieman.com) and tell me roughly when you chatted
  and what you asked. I'll delete it, usually within a few days. If you can't remember, it's gone after 7 days anyway.
- **Ask what I have.** The same address works for any question about your information.

If I change how the site handles information, I'll update this page and the date at the top.
