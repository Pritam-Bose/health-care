const SUGGESTIONS = [
  {
    title: "Explain Medical Abbreviations",
    prompt:
      "Explain the common medical abbreviations used in discharge summaries, such as PRN, NPO, BID and qHS.",
  },
  {
    title: "Simplify Discharge Instructions",
    prompt:
      "Simplify this discharge instruction into plain language: 'Take your medications as prescribed and follow up with your cardiologist in 2 weeks.'",
  },
  {
    title: "Explain Prescribed Medication Instructions",
    prompt:
      "Explain this medication instruction in plain language: 'Take metoprolol 25 mg by mouth twice daily with food.'",
  },
  {
    title: "Translate Clinical Instructions",
    prompt:
      "Translate this clinical instruction into plain language a patient can understand: 'NPO after midnight before the procedure.'",
  },
  {
    title: "Check Missing Instructions",
    prompt:
      "Check this discharge note for missing instructions: 'Patient discharged after surgery. Take prescribed medications.' What important instructions are missing?",
  },
  {
    title: "Ask About Clinical Documentation",
    prompt: "What information should a complete discharge summary always include?",
  },
];

export default function SuggestionCards({ onPick }: { onPick: (text: string) => void }) {
  return (
    <div className="cards">
      {SUGGESTIONS.map((s, i) => (
        <button key={s.title} className="card" onClick={() => onPick(s.prompt)}>
          <span className="num">{String(i + 1).padStart(2, "0")}</span>
          <span className="title">{s.title}</span>
        </button>
      ))}
    </div>
  );
}
