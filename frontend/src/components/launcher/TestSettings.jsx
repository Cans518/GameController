import { useI18n } from "../../i18n.jsx";

const TestSettings = ({ test, setTest }) => {
  const { t } = useI18n();

  return (
    <div className="flex flex-col items-center gap-2">
      <details>
        <summary>{t("launcher.testing")}</summary>
        <div className="flex flex-row items-center gap-2">
          <label htmlFor="no-delay">{t("launcher.noDelay")}</label>
          <input
            type="checkbox"
            checked={test.noDelay}
            id="no-delay"
            onChange={(e) => setTest({ ...test, noDelay: e.target.checked })}
          />
        </div>
        <div className="flex flex-row items-center gap-2">
          <label htmlFor="penalty-shootout">{t("launcher.penaltyShootout")}</label>
          <input
            type="checkbox"
            checked={test.penaltyShootout}
            id="penalty-shootout"
            onChange={(e) => setTest({ ...test, penaltyShootout: e.target.checked })}
          />
        </div>
      </details>
    </div>
  );
};

export default TestSettings;
