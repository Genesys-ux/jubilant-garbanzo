import type { CamKey } from "./three/CameraRig";

export type ShotId =
  | "hook_bollards"
  | "mockery_driver"
  | "tension_park"
  | "climax_crash"
  | "kids_candy_shock"
  | "analogy_iceberg"
  | "science_cutaway";

export interface CaptionChunk {
  text: string;
  startFrame: number;
  endFrame: number;
}

export interface ShotSpec {
  id: ShotId;
  name: string;
  durationInFrames: number;
  cam: CamKey[];
  focusWorldDistance?: number;
  focusWorldRange?: number;
  bokehScale?: number;
  shakeAt?: number;
  captions: CaptionChunk[];
}

export const FPS = 30;

export const SHOTS: ShotSpec[] = [
  // SHOT 1 (0 - 90f, 3.0s): Hook — Old man & 5 fresh yellow steel posts + rich bokeh on background!
  {
    id: "hook_bollards",
    name: "01 Hook - Five Steel Posts",
    durationInFrames: 90,
    focusWorldDistance: 3.55,
    focusWorldRange: 1.95,
    bokehScale: 6.2,
    cam: [
      { f: 0, pos: [0.42, 0.94, 5.45], look: [-0.82, 1.02, 1.55], fov: 58 },
      { f: 90, pos: [0.24, 0.88, 4.78], look: [-0.86, 1.02, 1.48], fov: 55 },
    ],
    captions: [
      { text: "He tore up", startFrame: 2, endFrame: 24 },
      { text: "the sidewalk", startFrame: 24, endFrame: 46 },
      { text: "for five little", startFrame: 46, endFrame: 68 },
      { text: "steel posts.", startFrame: 68, endFrame: 88 },
    ],
  },

  // SHOT 2 (90 - 195f, 3.5s): Mockery — Track Driver strutting past Old Man, then push-in on Driver + Pigeon!
  {
    id: "mockery_driver",
    name: "02 Mockery - Driver & Pigeon",
    durationInFrames: 105,
    focusWorldDistance: 3.45,
    focusWorldRange: 2.35,
    bokehScale: 6.2,
    cam: [
      { f: 0, pos: [0.34, 0.92, 3.45], look: [-0.08, 0.94, -0.15], fov: 59 },
      { f: 56, pos: [-0.06, 0.92, 4.45], look: [-0.18, 0.94, 0.48], fov: 58 },
      { f: 105, pos: [0.18, 0.96, 3.05], look: [0.16, 0.96, 0.45], fov: 54 },
    ],
    captions: [
      { text: "The delivery", startFrame: 2, endFrame: 24 },
      { text: "driver laughs,", startFrame: 24, endFrame: 48 },
      { text: "Are those for", startFrame: 48, endFrame: 76 },
      { text: "pigeons?", startFrame: 76, endFrame: 103 },
    ],
  },

  // SHOT 3 (195 - 270f, 2.5s): Tension — Road-level creep inches away from Bollard #01 (ZERO CLIPPING!)
  {
    id: "tension_park",
    name: "03 Tension - Inch From The Post",
    durationInFrames: 75,
    focusWorldDistance: 3.15,
    focusWorldRange: 1.5,
    bokehScale: 6.0,
    cam: [
      { f: 0, pos: [0.76, 0.56, 1.2], look: [0.22, 0.98, -2.55], fov: 56 },
      { f: 75, pos: [0.62, 0.52, 0.55], look: [0.18, 0.94, -2.65], fov: 52 },
    ],
    captions: [
      { text: "He creeps", startFrame: 2, endFrame: 22 },
      { text: "his truck", startFrame: 22, endFrame: 42 },
      { text: "almost kissing", startFrame: 42, endFrame: 58 },
      { text: "the posts.", startFrame: 58, endFrame: 73 },
    ],
  },

  // SHOT 4 (270 - 345f, 2.5s): Climax — Frontal impact! See-through shattered glass + hinged headlights + V-crumple!
  {
    id: "climax_crash",
    name: "04 Climax - Truck Impact",
    durationInFrames: 75,
    focusWorldDistance: 3.85,
    focusWorldRange: 1.85,
    bokehScale: 5.2,
    shakeAt: 18,
    cam: [
      { f: 0, pos: [0.22, 0.98, 2.15], look: [-0.34, 1.12, -2.35], fov: 58 },
      { f: 18, pos: [0.14, 0.96, 1.75], look: [-0.34, 1.12, -2.35], fov: 56 },
      { f: 75, pos: [-0.16, 1.02, 1.48], look: [-0.34, 1.08, -2.35], fov: 53 },
    ],
    captions: [
      { text: "It hits", startFrame: 6, endFrame: 22 },
      { text: "the first post—", startFrame: 22, endFrame: 46 },
      { text: "whole front folds.", startFrame: 46, endFrame: 73 },
    ],
  },

  // SHOT 5 (345 - 411f, 2.2s): Sidewalk Reaction — Two Kids at Candy & Sweets Window jump in startled shock!
  {
    id: "kids_candy_shock",
    name: "05 Reaction - Two Kids at Candy Window",
    durationInFrames: 66,
    focusWorldDistance: 1.82,
    focusWorldRange: 1.45,
    bokehScale: 4.6,
    shakeAt: 16,
    cam: [
      { f: 0, pos: [0.32, 0.84, -1.48], look: [-2.2, 0.96, -1.62], fov: 59 },
      { f: 66, pos: [0.18, 0.82, -1.52], look: [-2.2, 0.94, -1.64], fov: 56 },
    ],
    captions: [
      { text: "Two kids", startFrame: 2, endFrame: 20 },
      { text: "at the candy shop", startFrame: 20, endFrame: 44 },
      { text: "stay completely safe.", startFrame: 44, endFrame: 64 },
    ],
  },

  // SHOT 5 (360 - 435f, 2.5s): Analogy — Iceberg crane-down across ocean waterline (framed ~65% width!)
  {
    id: "analogy_iceberg",
    name: "05 Analogy - The Iceberg",
    durationInFrames: 75,
    focusWorldDistance: 9.2,
    focusWorldRange: 6.0,
    bokehScale: 2.2,
    cam: [
      { f: 0, pos: [0, 1.9, 8.6], look: [0, 0.05, 0], fov: 52 },
      { f: 75, pos: [0, -1.65, 9.8], look: [0, -1.65, 0], fov: 54 },
    ],
    captions: [
      { text: "Like an iceberg,", startFrame: 2, endFrame: 25 },
      { text: "what you see", startFrame: 25, endFrame: 48 },
      { text: "is the smallest part.", startFrame: 48, endFrame: 73 },
    ],
  },

  // SHOT 6 (435 - 540f, 3.5s): Science + Underground Cutaway + Golden Load Lines + CTA
  {
    id: "science_cutaway",
    name: "06 Science - Underground Concrete Slab & CTA",
    durationInFrames: 105,
    focusWorldDistance: 5.5,
    focusWorldRange: 3.2,
    bokehScale: 3.4,
    cam: [
      { f: 0, pos: [2.05, 0.12, -2.15], look: [-0.34, -0.18, -2.1], fov: 55 },
      { f: 34, pos: [2.45, -0.22, -2.0], look: [-0.34, -0.35, -2.0], fov: 55 },
      { f: 88, pos: [7.65, 0.95, 0.35], look: [-0.75, 0.25, -0.45], fov: 58 },
      { f: 105, pos: [8.1, 1.02, 0.5], look: [-0.75, 0.3, -0.45], fov: 58 },
    ],
    captions: [
      { text: "One meter deep,", startFrame: 2, endFrame: 32 },
      { text: "all five posts", startFrame: 32, endFrame: 58 },
      { text: "cast into one block.", startFrame: 58, endFrame: 86 },
    ],
  },
];

export const TOTAL_FRAMES = SHOTS.reduce((acc, s) => acc + s.durationInFrames, 0);
