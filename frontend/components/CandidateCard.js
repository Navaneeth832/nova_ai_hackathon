export default function CandidateCard({ candidate }) {
  return (
    <div className="rounded-xl border border-slate-700 bg-slate-900 p-5 shadow-md">
      <div className="flex items-center justify-between">
        <a className="text-lg font-semibold text-cyan-300" href={candidate.profile_url} target="_blank" rel="noreferrer">
          @{candidate.username}
        </a>
        <span className="rounded-md bg-cyan-500/20 px-3 py-1 text-sm font-medium text-cyan-300">
          Match: {candidate.final_score}
        </span>
      </div>
      <p className="mt-3 text-sm text-slate-300">⭐ Total Stars: {candidate.stars}</p>
      <p className="mt-2 text-sm text-slate-200">
        <span className="font-medium">Top Repositories:</span> {candidate.top_repositories.join(', ')}
      </p>
      <p className="mt-3 text-sm text-slate-400">{candidate.explanation}</p>
    </div>
  );
}
