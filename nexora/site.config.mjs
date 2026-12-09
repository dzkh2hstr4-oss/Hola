// Central configuration. Values come from environment variables (see .env.example).
// Nothing here is secret: checkout links and contact data are public by nature.
const env = process.env;

const clean = (v) => (v || '').trim();

export default {
  siteName: 'NEXORA AI',
  siteUrl: clean(env.SITE_URL).replace(/\/$/, '') || 'https://www.example.com',
  languages: ['es', 'en'],
  defaultLanguage: 'es',
  contactEmail: clean(env.CONTACT_EMAIL) || 'hello@example.com',
  checkout: {
    // Hosted checkout (Lemon Squeezy / Stripe Payment Links). Empty = not connected.
    growthKit: clean(env.CHECKOUT_URL_GROWTH_KIT),
  },
  prices: {
    growthKit: 19, // experimental launch price, EUR
    proPackRange: [29, 49],
    membershipRange: [9, 15],
  },
  legal: {
    owner: clean(env.LEGAL_OWNER_NAME),
    taxId: clean(env.LEGAL_TAX_ID),
    address: clean(env.LEGAL_ADDRESS),
    country: clean(env.LEGAL_COUNTRY) || 'España',
  },
  analytics: {
    domain: clean(env.ANALYTICS_DOMAIN),
    scriptUrl: clean(env.ANALYTICS_SCRIPT_URL),
  },
  lastUpdated: '2026-12-09',
};
