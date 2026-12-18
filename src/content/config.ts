import { defineCollection, z } from 'astro:content';

const posts = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    date: z.coerce.date(),
    tags: z.array(z.string()),
    image: z.string().optional(),
    redirectFrom: z.array(z.string()).optional(),
  }),
});

// Reports written by Claude, published by Chris from his projects site. The body is Chris's own introduction
// (may be empty); the report itself is public/claude/<slug>/report.pdf plus one picture per page.
const reports = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    date: z.coerce.date(),
    updated: z.coerce.date().optional(),
    project: z.string(),
    source: z.string().url().optional(),
    pages: z.array(z.object({ w: z.number(), h: z.number() })),
  }),
});

export const collections = { posts, reports };
