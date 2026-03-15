import { useState } from 'react';
import CandidateCard from '../components/CandidateCard';

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || 'http://127.0.0.1:8000';

export default function Home() {
  const [jobDescription, setJobDescription] = useState('');
  const [analysis, setAnalysis] = useState(null);
  const [candidates, setCandidates] = useState([]);
  const [ranked, setRanked] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleAnalyze = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/analyze_jd`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ job_description: jobDescription }),
      });
      const data = await res.json();
      setAnalysis(data);
    } finally {
      setLoading(false);
    }
  };

  const handleSearchCandidates = async () => {
    if (!analysis) return;
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/search_candidates`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ keywords: analysis.keywords, use_demo_data: true }),
      });
      const data = await res.json();
      setCandidates(data.candidates || []);
    } finally {
      setLoading(false);
    }
  };

  const handleRank = async () => {
    if (!analysis || candidates.length === 0) return;
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/rank_candidates`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          job_description: jobDescription,
          analyzed_jd: analysis,
          candidates,
        }),
      });
      const data = await res.json();
      setRanked(data.ranked_candidates || []);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="mx-auto min-h-screen max-w-5xl px-6 py-10">
      <h1 className="text-3xl font-bold text-white">NovaHire – AI Internship Candidate Matching</h1>
      <p className="mt-2 text-slate-400">Paste a job description, analyze requirements, discover candidates, and view ranked matches.</p>

      <section className="mt-8 rounded-xl border border-slate-700 bg-slate-900 p-6">
        <label className="mb-2 block text-sm font-medium text-slate-200">Job Description</label>
        <textarea
          className="h-44 w-full rounded-lg border border-slate-700 bg-slate-950 p-3 text-sm text-slate-100 outline-none"
          value={jobDescription}
          onChange={(e) => setJobDescription(e.target.value)}
          placeholder="Paste internship job description here..."
        />
        <div className="mt-4 flex flex-wrap gap-3">
          <button onClick={handleAnalyze} className="rounded-lg bg-cyan-600 px-4 py-2 text-sm font-semibold" disabled={loading}>
            Analyze JD
          </button>
          <button onClick={handleSearchCandidates} className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold" disabled={loading || !analysis}>
            Find Candidates
          </button>
          <button onClick={handleRank} className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold" disabled={loading || candidates.length === 0}>
            Rank Candidates
          </button>
        </div>
      </section>

      {analysis && (
        <section className="mt-8 rounded-xl border border-slate-700 bg-slate-900 p-6">
          <h2 className="text-xl font-semibold">Analyzed Job Summary</h2>
          <p className="mt-2"><span className="font-medium">Role:</span> {analysis.role_title}</p>
          <p className="mt-2 text-sm text-slate-300"><span className="font-medium">Must-have:</span> {analysis.must_have_skills.join(', ') || 'None inferred'}</p>
          <p className="mt-2 text-sm text-slate-300"><span className="font-medium">Good-to-have:</span> {analysis.good_to_have_skills.join(', ') || 'None inferred'}</p>
        </section>
      )}

      {ranked.length > 0 && (
        <section className="mt-8 space-y-4">
          <h2 className="text-xl font-semibold">Ranked Candidates</h2>
          {ranked.map((candidate) => (
            <CandidateCard key={candidate.username} candidate={candidate} />
          ))}
        </section>
      )}
    </main>
  );
}
