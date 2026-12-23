import React, { useEffect } from "react";
import { useThree } from "@react-three/fiber";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { CharacterBillboard } from "../chars/CharacterBillboard";
import { LAYOUT } from "../palette";
import type { ShotSpec } from "../shots";
import { CameraRig, evaluateCamera } from "./CameraRig";
import { FreshMartTruck } from "./FreshMartTruck";
import { IcebergScene } from "./IcebergScene";
import { PostFX, StreetLighting } from "./LightingAndPostFX";
import { StreetWorld } from "./StreetWorld";

export const ShotScene: React.FC<{ shot: ShotSpec }> = ({ shot }) => {
  const localFrame = useCurrentFrame();
  const gl = useThree((s) => s.gl);

  // Enable local clipping planes on WebGLRenderer for Bollard X-ray reveal
  useEffect(() => {
    gl.localClippingEnabled = true;
  }, [gl]);

  const evaluatedCam = evaluateCamera(shot.cam, localFrame, shot.shakeAt);

  // === SHOT 5: ICEBERG ANALOGY ===
  if (shot.id === "analogy_iceberg") {
    return (
      <>
        <CameraRig evaluated={evaluatedCam} />
        <StreetLighting isIceberg />
        <IcebergScene localFrame={localFrame} />
        <PostFX
          focusWorldDistance={shot.focusWorldDistance}
          focusWorldRange={shot.focusWorldRange}
          bokehScale={shot.bokehScale}
          bloomIntensity={0.45}
        />
      </>
    );
  }

  // === STREET SHOTS (1, 2, 3, 4, 6) ===
  let showInstallRubble = false;
  let showPigeon = false;
  let pigeonBob = 0;
  let bollard1Xray = 0;
  let cutawayMode = false;
  let loadProgress = 0;
  let rulerReveal = 0;

  let truckPos: [number, number, number] = [1.85, LAYOUT.roadY, -11.5];
  let truckRotY = 0;
  let truckWheelSpin = 0;
  let truckCrumple = 0;
  let truckPitch = 0;
  let impactElapsedSec: number | undefined = undefined;

  if (shot.id === "hook_bollards") {
    showInstallRubble = true;
    truckPos = [1.95, LAYOUT.roadY, -12.5];
  } else if (shot.id === "mockery_driver") {
    showPigeon = true;
    pigeonBob = Math.sin(localFrame * 0.32);
    truckPos = [1.65, LAYOUT.roadY, -4.6];
  } else if (shot.id === "tension_park") {
    // Anti-clipping placement: truck stays strictly in road lane (x=+1.14), stopping inches clear of Bollard #01!
    const zCreep = interpolate(localFrame, [0, 62], [-6.8, -4.92], {
      easing: Easing.out(Easing.cubic),
      extrapolateRight: "clamp",
    });
    truckPos = [1.14, LAYOUT.roadY, zCreep];
    truckRotY = -0.025;
    truckWheelSpin = (zCreep + 6.8) / 0.42;
  } else if (shot.id === "climax_crash") {
    // Truck slams head-on into Bollard #01 (z=-2.30, x=-0.34) — V-crumple hugs post tightly with ZERO clipping!
    const impactFrame = 18;
    const zApproach = interpolate(localFrame, [0, impactFrame], [-10.5, -4.78], {
      easing: Easing.in(Easing.quad),
      extrapolateRight: "clamp",
    });
    const zPost = interpolate(localFrame, [impactFrame, impactFrame + 14], [-4.78, -4.62], {
      easing: Easing.out(Easing.exp),
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    const truckZ = localFrame <= impactFrame ? zApproach : zPost;
    truckPos = [-0.34, LAYOUT.roadY, truckZ];
    truckRotY = 0.02;
    truckWheelSpin = (truckZ + 10.5) / 0.42;

    // Rapid crumple folding around immobile Bollard #01
    truckCrumple = interpolate(localFrame, [impactFrame, impactFrame + 7], [0, 1], {
      easing: Easing.out(Easing.exp),
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    // Rear wheels lift slightly on heavy stop then drop back down
    truckPitch =
      localFrame < impactFrame
        ? 0
        : interpolate(
            localFrame,
            [impactFrame, impactFrame + 9, impactFrame + 28],
            [0, -0.075, 0],
            {
              easing: Easing.out(Easing.quad),
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            }
          );

    // Speed-ramped elapsed time for cinematic slow-mo snow & glass burst
    if (localFrame >= impactFrame) {
      const df = localFrame - impactFrame;
      // 0.35x slow-mo during first 24 frames, then ramps smoothly
      impactElapsedSec = df < 24 ? (df * 0.35) / 30 : (24 * 0.35 + (df - 24) * 0.75) / 30;
    }
  } else if (shot.id === "kids_candy_shock") {
    // Stopped crumpled truck rests cleanly against Bollard #01 outside the candy shop
    truckPos = [-0.34, LAYOUT.roadY, -4.62];
    truckRotY = 0.02;
    truckCrumple = localFrame >= 16 ? 1 : 0;
  } else if (shot.id === "science_cutaway") {
    cutawayMode = true;
    // Yellow outer steel shell clips open to reveal concrete + rebar core
    bollard1Xray = interpolate(localFrame, [4, 22], [0, 1], {
      easing: Easing.inOut(Easing.cubic),
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    // "1 m" glowing depth ruler scales in right next to underground pipe
    rulerReveal = interpolate(localFrame, [16, 28, 52, 64], [0, 1, 1, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    // Glowing golden load-distribution waves travel across concrete slab during wide pull-back
    loadProgress = interpolate(localFrame, [52, 92], [0, 1], {
      easing: Easing.out(Easing.cubic),
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    // Crumpled truck rests cleanly against Bollard #01 behind the cutaway rebar core (anti-clipping!)
    truckPos = [-0.34, LAYOUT.roadY, -4.72];
    truckRotY = 0.02;
    truckCrumple = 0.92;
  }

  // === DYNAMIC CHARACTER ANIMATIONS (STRICTLY DETERMINISTIC, REACTIONS 0-3F BEFORE AUDIO BEAT) ===
  const driverZ =
    shot.id === "mockery_driver"
      ? interpolate(localFrame, [0, 62], [-1.35, 0.72], {
          easing: Easing.out(Easing.cubic),
          extrapolateRight: "clamp",
        })
      : 0;
  const driverWalkAmp =
    shot.id === "mockery_driver"
      ? interpolate(localFrame, [0, 52, 66], [1, 0.9, 0], { extrapolateRight: "clamp" })
      : 0;
  // Driver reaction switches to "laugh" 2 frames BEFORE "pigeons?" caption at frame 76!
  const driverExpr =
    shot.id === "mockery_driver" && localFrame >= 74 ? "laugh" : "smug";

  // Kids react in shock 3 frames BEFORE impact shake at frame 16!
  const kidsShockFrame = shot.id === "kids_candy_shock" ? 13 : 15;
  const kidsExpr = localFrame >= kidsShockFrame ? "shock" : "deadpan";
  const kidsJumpY =
    localFrame >= kidsShockFrame
      ? interpolate(localFrame, [kidsShockFrame, kidsShockFrame + 7, kidsShockFrame + 17], [0, 0.13, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 0;

  return (
    <>
      <CameraRig evaluated={evaluatedCam} />
      <StreetLighting />
      <StreetWorld
        showInstallRubble={showInstallRubble}
        showPigeon={showPigeon}
        pigeonBob={pigeonBob}
        bollard1Xray={bollard1Xray}
        cutawayMode={cutawayMode}
        loadProgress={loadProgress}
        rulerReveal={rulerReveal}
      />

      {/* FreshMart Delivery Truck */}
      <FreshMartTruck
        position={truckPos}
        rotationY={truckRotY}
        wheelSpin={truckWheelSpin}
        crumple={truckCrumple}
        pitch={truckPitch}
        impactElapsedSec={impactElapsedSec}
        headlightsOn
      />

      {/* === 2.5D LIVING DIE-CUT STANDEE MASKING-EFFECT CHARACTERS === */}
      {shot.id === "hook_bollards" && (
        <CharacterBillboard
          kind="oldman"
          expression={localFrame >= 44 ? "deadpan" : "weary"}
          pose={localFrame >= 44 ? "sternPoint" : "proudWeary"}
          reactionFrame={44}
          position={[-1.28, LAYOUT.sidewalkY, 2.16]}
          cameraPos={evaluatedCam.pos}
          localFrame={localFrame}
          walkPhase={0}
          walkAmp={0}
          bodyTilt={Math.sin(localFrame * 0.08) * 0.02}
        />
      )}

      {shot.id === "mockery_driver" && (
        <>
          <CharacterBillboard
            kind="oldman"
            expression={localFrame >= 46 ? "deadpan" : "weary"}
            pose={localFrame >= 46 ? "sternPoint" : "proudWeary"}
            reactionFrame={46}
            position={[-1.32, LAYOUT.sidewalkY, 0.68]}
            cameraPos={evaluatedCam.pos}
            localFrame={localFrame}
            bodyTilt={-0.015}
          />
          <CharacterBillboard
            kind="driver"
            expression={driverExpr}
            pose={localFrame >= 74 ? "mockLaugh" : "mockWalk"}
            reactionFrame={74}
            prop="sandwich"
            position={[0.64, LAYOUT.roadY + 0.012, driverZ]}
            cameraPos={evaluatedCam.pos}
            localFrame={localFrame}
            walkPhase={localFrame * 0.34}
            walkAmp={driverWalkAmp}
            bodyTilt={localFrame >= 74 ? Math.sin(localFrame * 0.45) * 0.038 : 0}
          />
        </>
      )}

      {shot.id === "kids_candy_shock" && (
        <>
          {/* Warm winter morning sun & candy-window glow illuminating sidewalk pavers & casting crisp kid shadows */}
          <directionalLight
            castShadow
            position={[3.8, 3.6, 1.4]}
            intensity={7.2}
            color="#FFF0D6"
            shadow-mapSize={[1024, 1024]}
            shadow-bias={-0.0003}
          />
          <pointLight position={[-0.95, 1.65, -1.55]} intensity={8.0} distance={7.0} decay={2} color="#FFDCA6" />
          {/* Fresh winter snow drift hugging the base of the Candy & Sweets storefront plinth */}
          <mesh position={[-2.02, LAYOUT.sidewalkY + 0.035, -1.55]} scale={[0.42, 0.085, 2.8]} receiveShadow>
            <sphereGeometry args={[0.5, 24, 14]} />
            <meshStandardMaterial color="#F2F6FC" roughness={0.68} />
          </mesh>
          {/* Two candy-shop kids framed full-body side-by-side in front of CANDY & SWEETS window! */}
          <CharacterBillboard
            kind="kidPink"
            expression={kidsExpr}
            pose={localFrame >= kidsShockFrame ? "kidShock" : "kidWatch"}
            reactionFrame={kidsShockFrame}
            prop="lollipopRed"
            height={1.0}
            position={[-1.54, LAYOUT.sidewalkY, -1.32]}
            jumpY={kidsJumpY}
            cameraPos={evaluatedCam.pos}
            localFrame={localFrame}
            bodyTilt={localFrame >= kidsShockFrame ? -0.045 : 0.015}
          />
          <CharacterBillboard
            kind="kidBlue"
            expression={kidsExpr}
            pose={localFrame >= kidsShockFrame ? "kidShock" : "kidWatch"}
            reactionFrame={kidsShockFrame}
            prop="lollipopCyan"
            height={1.06}
            position={[-1.48, LAYOUT.sidewalkY, -1.78]}
            jumpY={kidsJumpY * 0.88}
            cameraPos={evaluatedCam.pos}
            localFrame={localFrame}
            bodyTilt={localFrame >= kidsShockFrame ? 0.045 : -0.015}
          />
        </>
      )}

      <PostFX
        focusWorldDistance={
          cutawayMode
            ? Math.hypot(evaluatedCam.pos[0] - -0.34, evaluatedCam.pos[2] - -0.8)
            : shot.focusWorldDistance
        }
        focusWorldRange={shot.focusWorldRange}
        bokehScale={shot.bokehScale}
        bloomIntensity={cutawayMode ? 0.85 : 0.62}
      />
    </>
  );
};
