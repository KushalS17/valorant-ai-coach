import torch
import torch.nn as nn

class TemporalLSTM(nn.Module):
    def __init__(self, emb_dim=512, hidden_dim=128, num_layers=1, num_classes=3):
        super().__init__()
        self.lstm = nn.LSTM(input_size=emb_dim, hidden_size=hidden_dim,
                            num_layers=num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_dim, num_classes)

    def forward(self, x):
        # x shape: (batch, seq_len, emb_dim)
        out, (h, c) = self.lstm(x)
        last = h[-1]  # (batch, hidden)
        return self.fc(last)
