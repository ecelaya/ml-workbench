import { classLabel, type ClassLabels } from '../../lib/classMetadata';
import { InfoTooltip } from '../InfoTooltip';
import type { ExperimentResult } from '../../types/experiment';
import { formatMetric, visibleMetrics } from '../../lib/modelResults';
import { Note, Panel, Table } from '../eda/Shared';
import { CLASS_WEIGHT_NOTE } from '../../lib/baseline';
import { BaselinePanel } from './BaselinePanel';
import { SummaryCards } from './SummaryCards';
import { ConfusionHeatmap } from './ConfusionHeatmap';
import { RegressionPlots } from './RegressionPlots';
import { PipelineReport } from './PipelineReport';
export function ExperimentResults({ result, classLabels = {} }: { result: ExperimentResult; classLabels?: ClassLabels }) {
  const units = result.config.target_units ? ` · Unidades: ${result.config.target_units}` : '';
  return <div className="eda-stack"><Panel title="Evaluación sobre test" detail={`Objetivo: ${result.config.target}${units}. No se optimizan modelos ni umbrales con test.`}><div className="model-metrics">{visibleMetrics(result).map(metric => <article key={metric.name}><div className="metric-label">{metric.label}<InfoTooltip title={metric.label} explanation={metric.explanation}/></div><strong>{metric.formatted}</strong></article>)}</div><Note>{result.task_type === 'regression' ? 'MAE y RMSE conservan las unidades del objetivo. R² puede ser negativo y no está definido con objetivo constante en test.' : 'Accuracy se presenta como porcentaje; las demás métricas están en escala 0–1. Macro asigna el mismo peso a cada clase de la unión de train y test, con zero_division=0. Se ocultan las métricas no aplicables o no definidas.'}{result.positive_class && ` Clase positiva elegida para métricas binarias y ROC-AUC: ${classLabel(result.positive_class, classLabels)}. Sensibilidad coincide con recall positivo.`}</Note>{result.config.class_weight && <Note>{CLASS_WEIGHT_NOTE}</Note>}<SummaryCards items={[{ label: 'Observaciones recibidas', value: result.sizes.received }, { label: 'Excluidas por target ausente', value: result.sizes.excluded_target }, { label: 'Train', value: result.sizes.train }, { label: 'Test', value: result.sizes.test }, { label: 'Estratificación', value: result.stratified ? 'Sí' : 'No' }, { label: 'Entrenamiento (s)', value: result.training_seconds.toLocaleString('es-ES', { minimumFractionDigits: 2, maximumFractionDigits: 2 }), explanation: 'Tiempo de ajuste del preprocesamiento y del estimador exclusivamente con train.' }]}/></Panel>
    {result.baseline && <BaselinePanel baseline={result.baseline} reference={result.baseline.metrics} model={result.metrics} metrics={visibleMetrics(result).map(m => m.name)} task={result.config.task} scope="Ambos evaluados sobre test." labels={classLabels}/>}
    {result.confusion_matrix && <ConfusionHeatmap result={result} classLabels={classLabels}/>}
    {result.class_metrics.length > 0 && <Panel title="Métricas por clase" detail="Support: número de observaciones reales de cada clase en test. Métricas en escala 0–1."><div className="class-report"><Table headers={['Clase', 'Precision', 'Recall', 'F1', 'Support']} rows={result.class_metrics.map(row => [classLabel(row.label, classLabels), formatMetric('precision_positive', row.precision), formatMetric('recall_positive', row.recall), formatMetric('f1_positive', row.f1), row.support])}/></div></Panel>}
    {result.task_type === 'regression' && result.predictions.length > 0 && <RegressionPlots result={result}/>}
    <PipelineReport result={result}/>
    {result.warnings.length > 0 && <Panel title="Avisos del experimento">{result.warnings.map((warning, i) => <Note key={i}>{warning}</Note>)}</Panel>}
    <Panel title="Configuración del experimento" detail="Solicitud completa y parámetros del estimador. Las transformaciones aplicadas figuran en el resumen del pipeline ajustado."><details className="model-details"><summary>Ver configuración, versiones y parámetros del estimador</summary><pre>{JSON.stringify({ configuration: result.config, estimator_parameters: result.model_parameters, versions: result.library_versions }, null, 2)}</pre></details><Note>Precisión completa en la respuesta de la API; el redondeo solo se aplica en pantalla. Todo el pipeline se ajustó con train. No se conservan el archivo ni el modelo en el servidor.</Note></Panel></div>;
}
