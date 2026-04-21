import { useI18n } from "../../i18n.jsx";

const CompetitionSettings = ({ competitions, competition, setCompetition }) => {
  const { t } = useI18n();

  return (
    <div className="flex flex-row items-center gap-2">
      <label htmlFor="competition">{t("launcher.competition")}</label>
      <select
        value={competition.id}
        id="competition"
        onChange={(e) => setCompetition({ ...competition, id: e.target.value })}
      >
        {competitions.map((competition) => (
          <option key={competition.id} value={competition.id}>
            {competition.name}
          </option>
        ))}
      </select>
    </div>
  );
};

export default CompetitionSettings;
