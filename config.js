// ---------------------------------------------------------------------------
// Frontend configuration
//
// These values are PUBLIC by design and safe to commit:
//   - Supabase anon/publishable key: gated by Row Level Security, not a secret.
//   - Cloudinary unsigned upload preset: intended for client-side uploads.
//
// BACKEND_URL points at the local processing engine (Flask + COLMAP) described
// in the README. It defaults to localhost because the heavy 3D-reconstruction
// backend runs on your own machine. Change it if you tunnel/host it elsewhere.
// ---------------------------------------------------------------------------

export const CONFIG = {
  SUPABASE_URL: "https://vfltsvkpeaxqzqomprrh.supabase.co",
  SUPABASE_ANON_KEY: "sb_publishable_jp2b-ZTwVxyZc8YItd8iWA_SAyfVbLp",
  CLOUDINARY_CLOUD_NAME: "dwigfg6sh",
  CLOUDINARY_UPLOAD_PRESET: "fyp_upload",
  BACKEND_URL: "http://127.0.0.1:5000",
};

// Named re-exports for convenience.
export const SUPABASE_URL = CONFIG.SUPABASE_URL;
export const SUPABASE_ANON_KEY = CONFIG.SUPABASE_ANON_KEY;
export const CLOUDINARY_CLOUD_NAME = CONFIG.CLOUDINARY_CLOUD_NAME;
export const CLOUDINARY_UPLOAD_PRESET = CONFIG.CLOUDINARY_UPLOAD_PRESET;
export const BACKEND_URL = CONFIG.BACKEND_URL;
