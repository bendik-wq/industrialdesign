-- G&L Studio: viral clips (src/studio/clips.ts, src/studio/viral.ts). An on-demand action on any recording, separate
-- from the automatic edit (which can stay off): transcribe if needed, pick 3-5 moments, write a hook for each, render
-- 9:16 clips in the container.
-- One run per video. status: transcribing → picking → rendering → done; or failed (error says why, failed_stage is
-- where Retry starts).
CREATE TABLE IF NOT EXISTS studio_clip_runs (
  video_id TEXT PRIMARY KEY,
  status TEXT NOT NULL,
  progress REAL NOT NULL DEFAULT 0,
  detail TEXT,
  error TEXT,
  failed_stage TEXT,
  brain TEXT,                                      -- 'claude' | 'rules'
  issues TEXT,                                     -- what the checks changed in the brain's picks (plain sentences)
  tries INTEGER NOT NULL DEFAULT 0,                -- failures in the current stage (backoff, then failed)
  restarts INTEGER NOT NULL DEFAULT 0,             -- container restarts during the current render
  job_started INTEGER,                             -- ms; a container clips job was started (null = none)
  lease_until INTEGER,
  next_at INTEGER,
  flow_id TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_studio_clip_runs_status ON studio_clip_runs (status);

-- One row per clip. status: queued → rendering → ready; or failed (error). hook keeps the accent words as *word*.
CREATE TABLE IF NOT EXISTS studio_clips (
  video_id TEXT NOT NULL,
  n INTEGER NOT NULL,
  start_s REAL NOT NULL,
  end_s REAL NOT NULL,
  hook TEXT NOT NULL,
  score INTEGER,
  scores_json TEXT,                                -- {hook, curiosity, specificity, payoff, clarity} 0-10 each
  reason TEXT,
  quote TEXT,                                      -- what is said in the clip (for the hook checks and the sheet)
  status TEXT NOT NULL DEFAULT 'queued',
  r2_key TEXT,                                     -- clips/<id>-<n>.mp4
  cover_key TEXT,                                  -- clips/<id>-<n>.jpg
  size INTEGER,
  duration_s REAL,
  error TEXT,
  version INTEGER NOT NULL DEFAULT 0,              -- bumps on every render (the players' cache key)
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  PRIMARY KEY (video_id, n)
);
