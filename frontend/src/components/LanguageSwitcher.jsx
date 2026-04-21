import { useI18n } from "../i18n.jsx";

const LanguageSwitcher = () => {
  const { language, toggleLanguage, t } = useI18n();

  return (
    <button
      className="self-end px-3 py-1 rounded-md border border-gray-400 text-sm hover:bg-gray-100"
      onClick={toggleLanguage}
      type="button"
    >
      {language === "en" ? t("language.switch") : t("language.switch")}
    </button>
  );
};

export default LanguageSwitcher;
