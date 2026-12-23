import { Composition } from "remotion";
import { BollardStory } from "./BollardStory";
import { FPS, TOTAL_FRAMES } from "./shots";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="BollardStory"
        component={BollardStory}
        durationInFrames={TOTAL_FRAMES}
        fps={FPS}
        width={1080}
        height={1920}
      />
    </>
  );
};
