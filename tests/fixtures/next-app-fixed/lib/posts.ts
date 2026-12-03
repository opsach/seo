export type Post = { slug: string; title: string; description: string; author: string; published: string; updated: string; body: string }

const posts: Post[] = [
  {
    slug: 'first-post',
    title: 'How Automated Reminders Reduce Patient No-Shows',
    description: 'Two reminders, 48 hours and 2 hours before a visit, with a one-tap reschedule link: the pattern that cuts silent no-shows at small clinics.',
    author: 'Dana Reyes',
    published: '2026-05-14',
    updated: '2026-06-02',
    body: 'Reminders sent 48 hours and 2 hours before a visit give patients two chances to confirm or reschedule.',
  },
]

export async function getPost(slug: string): Promise<Post | undefined> {
  return posts.find((p) => p.slug === slug)
}

export async function getAllPosts(): Promise<Post[]> {
  return posts
}
