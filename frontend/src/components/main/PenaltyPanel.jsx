import PenaltyButton from "./PenaltyButton";
import { isPenaltyCallLegal, PENALTIES } from "../../actions.js";
import { translatePenaltyCall, useI18n } from "../../i18n.jsx";

const PenaltyPanel = ({ legalPenaltyActions, selectedPenaltyCall, setSelectedPenaltyCall }) => {
  const { t } = useI18n();

  return (
    <div className="grow grid grid-cols-2 gap-2">
      {PENALTIES.map((penalty, index) => (
        <PenaltyButton
          key={penalty[1]}
          label={translatePenaltyCall(t, penalty[1])}
          legal={isPenaltyCallLegal(legalPenaltyActions, index)}
          onClick={() => setSelectedPenaltyCall(selectedPenaltyCall === index ? null : index)}
          selected={selectedPenaltyCall === index}
        />
      ))}
    </div>
  );
};

export default PenaltyPanel;
