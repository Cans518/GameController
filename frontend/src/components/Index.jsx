import { useState } from "react";
import Launcher from "./Launcher";
import Main from "./Main";
import { I18nProvider } from "../i18n.jsx";

const Index = () => {
  const [launched, setLaunched] = useState(false);

  return (
    <I18nProvider>
      {launched ? <Main /> : <Launcher setLaunched={setLaunched} />}
    </I18nProvider>
  );
};

export default Index;
