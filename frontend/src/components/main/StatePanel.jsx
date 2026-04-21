import ActionButton from "./ActionButton";
import * as actions from "../../actions.js";
import { useI18n } from "../../i18n.jsx";

const StatePanel = ({ game, params, legalGameActions }) => {
  const { t } = useI18n();
  const inHalfTimeBreak =
    ((game.phase === "firstHalf" || game.phase === "firstExtraHalf") &&
      game.state === "finished") ||
    ((game.phase === "secondHalf" || game.phase === "secondExtraHalf") && game.state === "initial");
  const hasExtraTime = params.competition.extraHalfDuration != null;

  let stopResumeButton = (
    <div className="col-span-5">
      <ActionButton
        action={{ type: "stopPlay", args: { resume: game.stopped } }}
        active={game.stopped}
        label={game.stopped ? t("state.resumePlay") : t("state.stopPlay")}
        legal={legalGameActions[game.stopped ? actions.RESUME_PLAY : actions.STOP_PLAY]}
      />
    </div>
  );

  let readySideMap = {
    null: actions.START_KICK_OFF_NONE,
    home: actions.START_KICK_OFF_HOME,
    away: actions.START_KICK_OFF_AWAY,
  };
  let readyButton =
    game.phase != "penaltyShootout" &&
    (game.state === "initial" ||
      game.state === "timeout" ||
      ((game.phase === "firstHalf" || game.phase === "firstExtraHalf") &&
        game.state === "finished")) ? (
      <div className={inHalfTimeBreak ? "col-span-3" : "col-span-4"}>
          <ActionButton
            action={{ type: "startSetPlay", args: { side: game.kickingSide, setPlay: "kickOff" } }}
            label={t("state.ready")}
            legal={legalGameActions[readySideMap[game.kickingSide]]}
          />
      </div>
    ) : (
      <></>
    );

  let globalGameStuckButton =
    game.phase != "penaltyShootout" && game.state === "playing" ? (
      <ActionButton
        action={{ type: "globalGameStuck", args: null }}
        label={t("state.globalGameStuck")}
        legal={legalGameActions[actions.GLOBAL_GAME_STUCK]}
      />
    ) : (
      <></>
    );

  let setButton =
    game.phase === "penaltyShootout" || game.state === "ready" || game.state === "set" ? (
      <ActionButton
        action={
          game.phase === "penaltyShootout"
            ? { type: "waitForPenaltyShot", args: null }
            : { type: "waitForSetPlay", args: null }
        }
        label={t("state.set")}
        legal={
          legalGameActions[
            game.phase === "penaltyShootout"
              ? actions.WAIT_FOR_PENALTY_SHOT
              : actions.WAIT_FOR_SET_PLAY
          ]
        }
      />
    ) : (
      <></>
    );

  let playingButton =
    game.phase === "penaltyShootout" ||
    game.state === "ready" ||
    game.state === "set" ||
    game.state === "playing" ? (
      <div className={game.phase === "penaltyShootout" ? "col-span-2" : "col-span-1"}>
        <ActionButton
          action={
            game.phase === "penaltyShootout"
              ? { type: "freePenaltyShot", args: null }
              : { type: "freeSetPlay", args: null }
          }
          label={t("state.playing")}
          legal={
            legalGameActions[
              game.phase === "penaltyShootout" ? actions.FREE_PENALTY_SHOT : actions.FREE_SET_PLAY
            ]
          }
        />
      </div>
    ) : (
      <></>
    );

  let ballFreeButton =
    game.phase != "penaltyShootout" &&
    (game.state === "ready" || game.state === "set" || game.state === "playing") ? (
      <ActionButton
        action={{ type: "finishSetPlay", args: null }}
        label={t("state.ballFree")}
        legal={legalGameActions[actions.FINISH_SET_PLAY]}
      />
    ) : (
      <></>
    );

  let finishButton =
    game.phase === "penaltyShootout" ||
    game.state === "ready" ||
    game.state === "set" ||
    game.state === "playing" ? (
      <ActionButton
        action={
          game.phase === "penaltyShootout"
            ? { type: "finishPenaltyShot", args: null }
            : { type: "finishHalf", args: null }
        }
        label={t("state.finish")}
        legal={
          legalGameActions[
            game.phase === "penaltyShootout" ? actions.FINISH_PENALTY_SHOT : actions.FINISH_HALF
          ]
        }
      />
    ) : (
      <></>
    );

  // This button is still displayed when we are already in the Initial state of the second half.
  // This is because the state can switch automatically to the second half and it would be bad if
  // the operator clicked the button exactly at that time, but the button switches its meaning to
  // Ready before the button is actually clicked. Therefore, both buttons (Ready and Second Half)
  // are displayed during the entire half-time break, even though only one of them can be legal.
  let secondHalfButton = inHalfTimeBreak ? (
    <ActionButton
      action={{ type: "switchHalf", args: null }}
      label={t("state.secondHalf")}
      legal={legalGameActions[actions.SWITCH_HALF]}
    />
  ) : (
    <></>
  );

  let penaltyShootoutButtons =
    game.phase === (hasExtraTime ? "secondExtraHalf" : "secondHalf") &&
    game.state === "finished" ? (
      <>
        <div className="col-span-2">
          <ActionButton
            action={{ type: "startPenaltyShootout", args: { sides: "homeDefendsRightGoal" } }}
            label={t("state.penaltyShotsLeftGoal")}
            legal={legalGameActions[actions.START_PENALTY_SHOOTOUT_RIGHT]}
          />
        </div>
        <div className="col-span-2">
          <ActionButton
            action={{ type: "startPenaltyShootout", args: { sides: "homeDefendsLeftGoal" } }}
            label={t("state.penaltyShotsRightGoal")}
            legal={legalGameActions[actions.START_PENALTY_SHOOTOUT_LEFT]}
          />
        </div>
      </>
    ) : (
      <></>
    );

  let extraTimeButton =
    game.phase === "secondHalf" && game.state === "finished" && hasExtraTime ? (
      <div className="col-span-4">
        <ActionButton
          action={{ type: "startExtraTime", args: null }}
          label={t("state.extraTime")}
          legal={legalGameActions[actions.START_EXTRA_TIME]}
        />
      </div>
    ) : (
      <></>
    );

  let refereeTimeoutButton = (
    <ActionButton
      action={{ type: "timeout", args: { side: null } }}
      label={t("state.refereeTimeout")}
      legal={legalGameActions[actions.REFEREE_TIMEOUT]}
    />
  );

  return (
    <div className="grid grid-cols-5 auto-rows-fr gap-2">
      {stopResumeButton}
      {secondHalfButton}
      {penaltyShootoutButtons}
      {extraTimeButton}
      {readyButton}
      {globalGameStuckButton}
      {setButton}
      {playingButton}
      {ballFreeButton}
      {finishButton}
      {refereeTimeoutButton}
    </div>
  );
};

export default StatePanel;
