import type { NextConfig } from 'next'

// Next.js streams generateMetadata output into <body> on dynamically rendered routes,
// except for the user agents in this list. Its default list names Bingbot and the
// social scrapers but no AI crawler; setting the option replaces the default, so the
// default is repeated here and the AI crawlers are added. Verified on Next.js 16.4.6.
const config: NextConfig = {
  htmlLimitedBots:
    /[\w-]+-Google|Google-[\w-]+|Chrome-Lighthouse|Slurp|DuckDuckBot|baiduspider|yandex|sogou|bitlybot|tumblr|vkShare|quora link preview|redditbot|ia_archiver|Bingbot|BingPreview|applebot|facebookexternalhit|facebookcatalog|Twitterbot|LinkedInBot|Slackbot|Discordbot|WhatsApp|SkypeUriPreview|Yeti|googleweblight|GPTBot|OAI-SearchBot|ChatGPT-User|ClaudeBot|Claude-SearchBot|Claude-User|PerplexityBot|Perplexity-User|Amazonbot|meta-externalagent|CCBot|Bytespider|DuckAssistBot|MistralAI-User/i,
}

export default config
