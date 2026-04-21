import { useI18n } from "../../i18n.jsx";

const WindowSettings = ({ window, setWindow }) => {
  const { t } = useI18n();

  return (
    <div className="flex flex-row items-center gap-2">
      <label htmlFor="fullscreen">{t("launcher.fullscreen")}</label>
      <input
        type="checkbox"
        checked={window.fullscreen}
        id="fullscreen"
        onChange={(e) => setWindow({ ...window, fullscreen: e.target.checked })}
      />
    </div>
  );
};

export default WindowSettings;
