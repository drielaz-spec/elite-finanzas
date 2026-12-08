// Aquí se registra cada escena. Para una escena nueva: copia la carpeta de la escena que más se parezca a tu historia
// (src/escenas/...), renómbrala y agrega su <Composition> abajo (id sin espacios, 1080x1920, 30 fps).
import React from "react";
import { Composition } from "remotion";
import { Puente, PUENTE_FRAMES } from "./escenas/puente/Puente";
import { Fonda, FONDA_FRAMES } from "./escenas/fonda/Fonda";
import { Jurado, JURADO_FRAMES } from "./escenas/jurado/Jurado";
import { Comisaria, COMISARIA_FRAMES } from "./escenas/comisaria/Comisaria";
import { Calle } from "./escenas/calle/Calle";

export const Root: React.FC = () => (
  <>
    <Composition id="Puente" component={Puente} durationInFrames={PUENTE_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="Fonda" component={Fonda} durationInFrames={FONDA_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="Jurado" component={Jurado} durationInFrames={JURADO_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="Comisaria" component={Comisaria} durationInFrames={COMISARIA_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="Calle" component={Calle} durationInFrames={300} fps={30} width={1080} height={1920} />
  </>
);
