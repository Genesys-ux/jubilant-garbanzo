// Locked visual palette & spatial layout calibrated from reference video
// (snapgram.io_h0c2fed2kmil.mp4) and global 2.5D production rules.

export const PALETTE = {
  // Hero props
  bollardYellow: "#F9C102",
  bollardReflective: "#FDF3E4",
  bollardPlate: "#E2A604",

  // Victorian street architecture
  shopGreen: "#154E25",
  shopTeal: "#092422",
  bakeryTeal: "#124B3F",
  signGold: "#F7D896",
  brickWarm: "#C55A34",
  brickMuted: "#B04E2E",
  plasterWarm: "#C9A67D",
  windowCream: "#EFE9DC",

  // Ground & weather
  sidewalkStone: "#A8907B",
  cobbleRoad: "#5E5466",
  snowPure: "#EEF4FA",
  snowShadow: "#B6CBE3",
  soilDark: "#4B2918",
  concreteRaw: "#8F8B84",
  rebarRust: "#6A361E",

  // Sky & atmosphere
  skyZenith: "#2E5698",
  skyMid: "#4775B8",
  skyHorizon: "#C4D6EE",
  fogWinter: "#B8CCE6",

  // Lights
  sunWarm: "#FFD29A",
  hemiSky: "#9AC0FF",
  hemiGround: "#59483D",
  lampGlow: "#FBE97B",
  interiorWarm: "#FFB866",
  loadLineGold: "#FFB627",

  // Truck
  truckWhite: "#EAE3DF",
  truckRed: "#CF2A26",
  truckOrange: "#E9651E",
  truckTrim: "#1E1F24",

  // 2.5D Character rules (strictly flat white head, dark plum-brown outline)
  charHead: "#FFFFFF",
  charOutline: "#261829",
  oldManShirt: "#8F6543",
  oldManApron: "#2E5A44",
  driverCap: "#CA2328",
  driverVest: "#E35A21",
  kidPink: "#E5638A",
  kidYellow: "#E5B42C",
  kidBlue: "#2E60A8",
  kidNavy: "#243A64",
} as const;

export const LAYOUT = {
  roadY: 0,
  sidewalkY: 0.14,
  curbX: 0,
  facadeX: -3.45,
  oppositeFacadeX: 6.8,
  bollardX: -0.34,
  bollardZ: [-2.3, -1.15, 0.0, 1.15, 2.3] as const,
} as const;

export const GRADING = {
  exposure: 0.42,
  envIntensity: 0.55,
  saturation: 0.2, // +20% -> 1.2x
  contrast: 0.22, // +22% -> 1.22x
  vignetteDarkness: 0.55,
  vignetteOffset: 0.28,
} as const;
