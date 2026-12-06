const SUGGESTIONS = [
  "2 bedroom to rent in Ntinda under 1.5 million",
  "Houses for sale under 200 million",
  "What's near Kira? Is it good for a family?",
  "I earn 4 million a month. Can I afford a 150 million house?",
];

export default function WelcomeScreen({ onPick }: { onPick: (text: string) => void }) {
  return (
    <div className="mx-auto flex max-w-2xl flex-col items-center py-12 text-center sm:py-20">
      <span className="rounded-full bg-terracotta-light px-3 py-1 text-xs font-medium text-terracotta">
        Rent · Buy · Explore Kampala
      </span>
      <h2 className="mt-5 font-display text-4xl font-semibold leading-tight text-forest sm:text-5xl">
        Find a place that feels like home.
      </h2>
      <p className="mt-4 max-w-lg text-muted">
        Tell me your budget, area and what you need. I&apos;ll search listings, check what you can afford
        and look up what&apos;s nearby.
      </p>
      <div className="mt-10 grid w-full gap-3 sm:grid-cols-2">
        {SUGGESTIONS.map((text) => (
          <button
            key={text}
            onClick={() => onPick(text)}
            className="rounded-2xl border border-sand bg-white px-4 py-3 text-left text-sm text-ink shadow-sm transition hover:-translate-y-0.5 hover:border-sage hover:shadow-md"
          >
            {text}
          </button>
        ))}
      </div>
    </div>
  );
}
