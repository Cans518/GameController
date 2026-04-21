import ActionButton from "./ActionButton";
import * as actions from "../../actions.js";
import { translatePenaltyCall, useI18n } from "../../i18n.jsx";

const getActionName = (action, t) => {
  switch (action.type) {
    case "addExtraTime":
      return t("undo.addExtraTime");
    case "finishHalf":
    case "finishPenaltyShot":
      return t("undo.finish");
    case "finishSetPlay":
      return t("undo.setPlayComplete");
    case "freePenaltyShot":
    case "freeSetPlay":
      return t("undo.playing");
    case "globalGameStuck":
      return t("undo.globalGameStuck");
    case "goal":
      return t("undo.goal");
    case "penalize": {
      const penalty = actions.PENALTIES.find((penalty) => penalty[1] === action.args.call);
      if (penalty) {
        return translatePenaltyCall(t, penalty[1]);
      }
      return t("undo.penalize");
    }
    case "selectPenaltyShotPlayer":
      return t("undo.select");
    case "startExtraTime":
      return t("undo.extraTime");
    case "startPenaltyShootout":
      return t("undo.penaltyShootout");
    case "startSetPlay":
      switch (action.args.setPlay) {
        case "kickOff":
          return t("undo.ready");
        case "directFreeKick":
          return t("team.directFreeKick");
        case "indirectFreeKick":
          return t("team.indirectFreeKick");
        case "penaltyKick":
          return t("team.penaltyKick");
        case "throwIn":
          return t("team.throwIn");
        case "goalKick":
          return t("team.goalKick");
        case "cornerKick":
          return t("team.cornerKick");
      }
      break;
    case "stopPlay":
      return action.args.resume ? t("undo.resumePlay") : t("undo.stopPlay");
    case "substitute":
      return t("undo.substitute");
    case "switchHalf":
      return t("undo.secondHalf");
    case "timeout":
      return action.args.side ? t("undo.timeout") : t("undo.refereeTimeout");
    case "unpenalize":
      return t("undo.unpenalize");
    case "waitForPenaltyShot":
    case "waitForSetPlay":
      return t("undo.set");
  }
  return action.type;
};

const UndoPanel = ({ undoActions, legalUndoActions }) => {
  const { t } = useI18n();

  return (
    <div className="flex flex-row-reverse gap-2 h-10">
      {legalUndoActions.map((legal, index) => (
        <ActionButton
          action={{ type: "undo", args: { states: index + 1 } }}
          label={
            index < undoActions.length ? getActionName(undoActions[index], t) : t("undo.default")
          }
          legal={legal}
          key={index}
        />
      ))}
    </div>
  );
};

export default UndoPanel;
