// Runs an open-source model on this computer. tools/draft.py starts it, sends
// one JSON request per line, and reads one JSON answer per line.
// The prompt is written out by hand in the Qwen format, with an empty think
// block, so the model answers straight away instead of reasoning out loud.
import readline from "node:readline";
import {getLlama, LlamaCompletion, LlamaLogLevel} from "node-llama-cpp";

const llama = await getLlama({gpu: false, logLevel: LlamaLogLevel.error});
const model = await llama.loadModel({modelPath: process.argv[2]});
const context = await model.createContext({contextSize: 8192});
const completion = new LlamaCompletion({contextSequence: context.getSequence()});

for await (const line of readline.createInterface({input: process.stdin})) {
    const {system, user, schema} = JSON.parse(line);
    const prompt = `<|im_start|>system\n${system}<|im_end|>\n<|im_start|>user\n${user}<|im_end|>\n` +
        "<|im_start|>assistant\n<think>\n\n</think>\n\n";
    const text = await completion.generateCompletion(model.tokenize(prompt, true), {
        grammar: schema ? await llama.createGrammarForJsonSchema(schema) : undefined,
        maxTokens: 500, temperature: 0.4, topP: 0.9, seed: 7,
        customStopTriggers: ["<|im_end|>"]
    });
    process.stdout.write(JSON.stringify({text}) + "\n");
}
process.exit(0);
