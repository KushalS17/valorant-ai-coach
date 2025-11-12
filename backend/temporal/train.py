import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from torch.utils.data import Dataset, DataLoader
from model import TemporalLSTM

class SyntheticDataset(Dataset):
    def __init__(self, n=2000, seq_len=8, emb_dim=512):
        self.data = np.random.randn(n, seq_len, emb_dim).astype('float32')
        self.labels = np.random.randint(0, 2, size=(n, 3)).astype('float32')
    def __len__(self):
        return len(self.data)
    def __getitem__(self, idx):
        return self.data[idx], self.labels[idx]

def train():
    ds = SyntheticDataset()
    dl = DataLoader(ds, batch_size=32, shuffle=True)
    model = TemporalLSTM(emb_dim=512)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)
    opt = optim.Adam(model.parameters(), lr=1e-3)
    crit = nn.BCEWithLogitsLoss()
    for epoch in range(5):
        tot = 0.0
        model.train()
        for xb, yb in dl:
            xb = torch.tensor(xb, device=device)
            yb = torch.tensor(yb, device=device)
            pred = model(xb)
            loss = crit(pred, yb)
            opt.zero_grad(); loss.backward(); opt.step()
            tot += float(loss.item())
        print(f"Epoch {epoch+1} loss {tot/len(dl):.4f}")
    torch.save(model.state_dict(), "temporal_lstm.pt")
    print("Saved temporal_lstm.pt")

if __name__ == "__main__":
    train()
