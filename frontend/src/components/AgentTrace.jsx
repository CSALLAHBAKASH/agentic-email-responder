import { useState } from 'react';

const TOOL_LABELS = {
  categorize_email: 'Categorized the email',
  draft_reply: 'Drafted a reply',
  flag_urgent: 'Checked urgency',
};

function formatOutput(tool, output) {
  if (!output) return null;
  if (tool === 'categorize_email') {
    return `${output.category} (${Math.round(output.confidence * 100)}% confidence) — ${output.reason}`;
  }
  if (tool === 'flag_urgent') {
    return `${output.is_urgent ? 'Urgent' : 'Not urgent'} — ${output.reason}`;
  }
  if (tool === 'draft_reply') {
    return `"${output.draft_text.slice(0, 80)}${output.draft_text.length > 80 ? '…' : ''}"`;
  }
  return JSON.stringify(output);
}

export default function AgentTrace({ trace }) {
  const [open, setOpen] = useState(false);

  if (!trace || trace.length === 0) return null;

  return (
    <div className="border rounded-md">
      <button
        onClick={() => setOpen(!open)}
        className="w-full text-left px-4 py-2 text-sm font-medium text-gray-700 flex justify-between"
      >
        <span>Agent reasoning ({trace.length} step{trace.length === 1 ? '' : 's'})</span>
        <span>{open ? '−' : '+'}</span>
      </button>

      {open && (
        <ol className="border-t divide-y">
          {trace.map((step) => (
            <li key={step.step} className="px-4 py-3 text-sm">
              <div className="flex gap-2">
                <span className="text-gray-400 font-mono">{step.step}.</span>
                <div>
                  <p className="font-medium text-gray-800">
                    {TOOL_LABELS[step.tool] || step.tool}
                  </p>
                  <p className="text-gray-600">{formatOutput(step.tool, step.output)}</p>
                </div>
              </div>
            </li>
          ))}
        </ol>
      )}
    </div>
  );
}