import { useEffect } from "react";
import { Link } from "react-router-dom";
import { Page, PageTitle } from "../components/ui";
import { siteConfig } from "../siteConfig";

const { name, contactEmail, jurisdiction, legalUpdated } = siteConfig;

const useTitle = (t) =>
  useEffect(() => {
    document.title = `${t} · ${name}`;
    return () => { document.title = name; };
  }, [t]);

const Legal = ({ title, kicker = "Legal", updated = true, children }) => {
  useTitle(title);
  return (
    <Page>
      <div className="max-w-2xl mx-auto">
        <PageTitle kicker={kicker}>{title}</PageTitle>
        {updated && <p className="-mt-4 mb-8 text-sm text-muted">Last updated {legalUpdated}</p>}
        <div className="space-y-4 text-base leading-relaxed text-text-800">{children}</div>
      </div>
    </Page>
  );
};

const H = ({ children }) => <h2 className="!mt-10 !mb-0 font-serif text-xl font-bold text-fg">{children}</h2>;
const List = ({ items }) => (
  <ul className="list-disc pl-5 space-y-2">{items.map((t, i) => <li key={i}>{t}</li>)}</ul>
);
const Mail = () =>
  contactEmail ? (
    <a className="underline break-all" href={`mailto:${contactEmail}`}>{contactEmail}</a>
  ) : (
    <Link className="underline" to="/contact">our contact page</Link>
  );

export const PrivacyPage = () => (
  <Legal title="Privacy Policy">
    <p>
      This policy explains what {name} collects when you read the site or create an account, what we do
      with it, and the choices you have.
    </p>

    <H>What we collect</H>
    <List items={[
      "Account details: your name, email address and phone number, and a password. Passwords are stored in a scrambled (hashed) form, so we cannot read them.",
      "What you post: comments, forum threads and replies, community blog posts and, for writers, articles. These are public and show your name.",
      "Reading counts: when you open an article we add one to its view counter. The counter is not tied to your account.",
      "Technical logs: like most websites, our servers and hosting provider may record technical details such as IP address, browser type and the time of each request, for security and troubleshooting.",
    ]} />

    <H>What is stored in your browser</H>
    <p>We do not use advertising or analytics cookies. The site keeps a few items in your browser so it works:</p>
    <List items={[
      "A sign-in token, so you stay signed in. It is removed when you sign out.",
      "Your light or dark theme choice.",
      "A short-lived marker (cleared when you close the tab) so that one visit counts as one read.",
    ]} />

    <H>How we use your information</H>
    <List items={[
      "To run your account and show your contributions.",
      "To keep the site safe, including removing abusive content and preventing misuse.",
      "To contact you about your account or a request you made.",
    ]} />
    <p>We do not sell your personal information.</p>

    <H>Third parties</H>
    <p>
      The Watch page shows highlight videos from YouTube. Loading the page fetches video thumbnails from
      YouTube’s servers, and playing a video loads YouTube’s player (we use its privacy-enhanced mode),
      so Google may receive technical information such as your IP address. Their own privacy policy
      applies to that. Our hosting and infrastructure providers also process data on our behalf.
    </p>

    <H>How long we keep it</H>
    <p>
      We keep your account and contributions while your account is active. You can delete your own
      comments, replies and posts at any time. To close your account or have personal details removed,
      contact us at <Mail />.
    </p>

    <H>Your choices</H>
    <p>
      You can ask to see, correct or delete the personal information we hold about you by contacting <Mail />.
      You can also clear your browser storage at any time, which signs you out and resets your theme.
    </p>

    <H>Security</H>
    <p>
      We use reasonable measures to protect your information, such as hashing passwords. No online
      service is completely secure, so please choose a strong, unique password.
    </p>

    <H>Children</H>
    <p>{name} is not aimed at children under 13, and we do not knowingly collect their personal information.</p>

    <H>Changes</H>
    <p>If we change this policy we will update the date at the top. Continued use of the site means you accept the updated policy.</p>

    <H>Contact</H>
    <p>Questions about this policy: <Mail />.</p>
  </Legal>
);

export const TermsPage = () => (
  <Legal title="Terms of Service">
    <p>By using {name} you agree to these terms. If you do not agree, please do not use the site.</p>

    <H>Your account</H>
    <List items={[
      "Give accurate details when you sign up, and keep your password private. You are responsible for activity on your account.",
      "Everyone starts as a reader. Our editors may give some accounts writing or editing roles, and may change or remove them.",
    ]} />

    <H>What you post</H>
    <p>
      You keep ownership of what you write. By posting a comment, forum message, blog post or article you
      give {name} permission to display it on the site and to remove or edit it where needed, for example
      to fix formatting or remove a rule-breaking part.
    </p>
    <p>Do not post anything that:</p>
    <List items={[
      "is unlawful, threatening, harassing or hateful;",
      "shares someone’s private information without their permission;",
      "infringes someone else’s copyright or other rights;",
      "is spam, advertising or impersonates another person;",
      "contains malware or tries to disrupt the site.",
    ]} />

    <H>Moderation</H>
    <p>
      We may remove content and suspend or close accounts that break these terms, at our discretion. To
      report something, write to <Mail /> with a link to it.
    </p>

    <H>Our content</H>
    <p>
      Articles, graphics and the {name} name and logo belong to {name} or its contributors. You may read
      and share links to them, but please do not copy or republish them without permission. Opinions in
      blog posts, comments and the forum are those of their authors.
    </p>

    <H>Accuracy</H>
    <p>
      We work to report accurately, and we will correct clear mistakes (tell us at <Mail />). Scores,
      fixtures and news can change quickly, and the site is provided “as is”, without any promise that
      it is complete, current or always available.
    </p>

    <H>Third-party content</H>
    <p>Videos and links may come from other services. We do not control them and are not responsible for them.</p>

    <H>Liability</H>
    <p>
      To the extent the law allows, {name} is not liable for losses arising from your use of the site or
      from content posted by other users. Nothing in these terms limits rights you have that cannot be
      limited by law.
    </p>

    <H>Changes</H>
    <p>We may update these terms. The date at the top shows the latest version, and using the site after a change means you accept it.</p>

    {jurisdiction && (
      <>
        <H>Governing law</H>
        <p>These terms are governed by the laws of {jurisdiction}.</p>
      </>
    )}

    <H>Contact</H>
    <p>Questions about these terms: <Mail />. See also our <Link className="underline" to="/privacy">Privacy Policy</Link>.</p>
  </Legal>
);

const Topic = ({ title, children }) => (
  <li className="border-t border-[var(--border)] py-4">
    <h2 className="!m-0 font-serif text-lg font-bold text-fg">{title}</h2>
    <p className="mt-1">{children}</p>
  </li>
);

export const ContactPage = () => (
  <Legal title="Contact Us" kicker={name} updated={false}>
    {contactEmail ? (
      <p>
        The best way to reach us is by email:{" "}
        <a className="inline-flex items-center min-h-11 font-semibold underline break-all" href={`mailto:${contactEmail}`}>{contactEmail}</a>
      </p>
    ) : (
      <p>Contact details are being set up. Please check back soon.</p>
    )}
    <p>Tell us what it is about so we can send it to the right person:</p>
    <ul>
      <Topic title="Corrections">Spotted a mistake in an article? Send the link and what should change.</Topic>
      <Topic title="Report content">Include a link to the comment, forum post or blog post and what is wrong with it.</Topic>
      <Topic title="Your account or privacy">Ask to see, fix or delete your information, or close your account. Write from the email address on your account.</Topic>
      <Topic title="Write for us">Interested in becoming an author? Tell us a little about yourself and what you would cover.</Topic>
    </ul>
    <p>
      For how we handle your information see the <Link className="underline" to="/privacy">Privacy Policy</Link>; for the
      rules of the site see the <Link className="underline" to="/terms">Terms of Service</Link>.
    </p>
  </Legal>
);
